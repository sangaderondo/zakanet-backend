# database/db_manager.py
from database.db_connection import DBConnection
from datetime import datetime
import sqlite3

class ZakaDatabaseManager:
    
    DB_PATH = "/home/pi/zakanet_v1/database/ZakaDatabase.db"

    @staticmethod
    def get_connection():
        return sqlite3.connect(
            ZakaDatabaseManager.DB_PATH,
            check_same_thread=False
        )


    """
    Accès centralisé à la base Zakanet
    """

    # ---------- DEVICE TYPES ----------

    @staticmethod
    def get_device_types():
        with DBConnection.get_connection() as conn:
            return conn.execute(
                "SELECT id, code, label FROM device_types"
            ).fetchall()

    # ---------- CHANNELS ----------

    @staticmethod
    def get_channel(channel_id):
        with DBConnection.get_connection() as conn:
            return conn.execute(
                "SELECT * FROM channels WHERE id = ?",
                (channel_id,)
            ).fetchone()

    @staticmethod
    def get_all_channels():
        conn = ZakaDatabaseManager.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
               id,
               box_id,
               channel_number,
               direction,
               type,
               enabled,
               state,
               gpio_pin
               FROM channels
               WHERE enabled = 1
               ORDER BY channel_number

        """)

        rows = cursor.fetchall()
        conn.close()

        return [
            {
                "id": r[0],
                "box_id": r[1],
                "number": r[2],
                "direction": r[3],
                "type": r[4],
                "is_enabled": r[5],
                "state": r[6],
                "gpio_pin": r[7],
            }
            for r in rows
        ]


    @staticmethod
    def update_channel_state(channel_id: int, new_state: int):
        """
        Met à jour l'état ON/OFF + runtime
        """
        now = datetime.utcnow()

        with DBConnection.get_connection() as conn:
            ch = conn.execute(
                "SELECT state, last_on_at, runtime_seconds FROM channels WHERE id = ?",
                (channel_id,)
            ).fetchone()

            if not ch:
                raise ValueError("Channel inexistant")

            runtime = ch["runtime_seconds"] or 0

            # OFF -> ON
            if ch["state"] == 0 and new_state == 1:
                conn.execute("""
                    UPDATE channels
                    SET state = 1,
                        last_on_at = ?,
                        last_state_change_at = ?
                    WHERE id = ?
                """, (now, now, channel_id))

            # ON -> OFF
            elif ch["state"] == 1 and new_state == 0:
                elapsed = (now - datetime.fromisoformat(ch["last_on_at"])).total_seconds()
                runtime += int(elapsed)

                conn.execute("""
                    UPDATE channels
                    SET state = 0,
                        runtime_seconds = ?,
                        last_state_change_at = ?
                    WHERE id = ?
                """, (runtime, now, channel_id))

            conn.commit()

    # ---------- DEVICES ----------

    @staticmethod
    def get_devices():
        with DBConnection.get_connection() as conn:
            return conn.execute("""
                SELECT d.*, dt.code AS device_type
                FROM devices d
                JOIN device_types dt ON dt.id = d.device_type_id
                WHERE d.is_active = 1
            """).fetchall()

    @staticmethod
    def create_device(data: dict):
        """
        data = {
            name, display_name, device_type_id,
            channel_id, room_id, power_watt
        }
        """
        with DBConnection.get_connection() as conn:
            # règle métier : 1 device = 1 channel
            existing = conn.execute(
                "SELECT id FROM devices WHERE channel_id = ?",
                (data["channel_id"],)
            ).fetchone()

            if existing:
                raise ValueError("Ce channel est déjà utilisé par un device")

            conn.execute("""
                INSERT INTO devices (
                    name, display_name, device_type_id,
                    channel_id, room_id, power_watt
                ) VALUES (?, ?, ?, ?, ?, ?)
            """, (
                data["name"],
                data["display_name"],
                data["device_type_id"],
                data["channel_id"],
                data.get("room_id"),
                data.get("power_watt", 0)
            ))
            conn.commit()

    # ---------- SWITCHES ----------

    @staticmethod
    def get_switches():
        with DBConnection.get_connection() as conn:
            return conn.execute("""
                SELECT ps.*, d.display_name AS device_name
                FROM physical_switches ps
                JOIN devices d ON d.id = ps.device_id
                WHERE ps.is_active = 1
            """).fetchall()

    @staticmethod
    def create_switch(data: dict):
        """
        data = {
            name, label, box_id, channel_id,
            switch_type, device_id
        }
        """
        with DBConnection.get_connection() as conn:
            conn.execute("""
                INSERT INTO physical_switches (
                    name, label, box_id,
                    channel_id, switch_type, device_id
                ) VALUES (?, ?, ?, ?, ?, ?)
            """, (
                data["name"],
                data["label"],
                data["box_id"],
                data["channel_id"],
                data["switch_type"],
                data["device_id"]
            ))
            conn.commit()
    @staticmethod
    def compute_device_energy(device_id: int):
        """
        Calcule l'énergie totale consommée par un device (Wh)
        """
        with DBConnection.get_connection() as conn:
            row = conn.execute("""
                SELECT c.runtime_seconds, d.power_watt
                FROM devices d
                JOIN channels c ON c.id = d.channel_id
                WHERE d.id = ?
            """, (device_id,)).fetchone()

            if not row:
                raise ValueError("Device introuvable")

            runtime = row["runtime_seconds"] or 0
            power = row["power_watt"] or 0

            return round((runtime * power) / 3600, 2)
@staticmethod
def snapshot_daily_energy():
    """
    Sauvegarde l'énergie journalière de tous les devices
    """
    today = date.today().isoformat()

    with DBConnection.get_connection() as conn:
        devices = conn.execute("""
            SELECT d.id, c.runtime_seconds, d.power_watt
            FROM devices d
            JOIN channels c ON c.id = d.channel_id
            WHERE d.is_active = 1
        """).fetchall()

        for d in devices:
            energy = (d["runtime_seconds"] * d["power_watt"]) / 3600

            conn.execute("""
                INSERT OR REPLACE INTO energy_daily
                (device_id, date, runtime_seconds, energy_wh)
                VALUES (?, ?, ?, ?)
            """, (
                d["id"],
                today,
                d["runtime_seconds"],
                round(energy, 2)
            ))

        conn.commit()
