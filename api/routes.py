# api/routes.py
from flask import Blueprint, jsonify, request
from database.db_manager import ZakaDatabaseManager
from core.output_controller import OutputController
from api.app import socketio

api_bp = Blueprint("api", __name__)

# ---------- STATUS ----------

@api_bp.route("/status")
def status():
    devices = ZakaDatabaseManager.get_devices()
    data = []

    for d in devices:
        energy = ZakaDatabaseManager.compute_device_energy(d["id"])
        data.append({
            "id": d["id"],
            "name": d["display_name"],
            "type": d["device_type"],
            "state": ZakaDatabaseManager.get_channel(d["channel_id"])["state"],
            "power_watt": d["power_watt"],
            "energy_wh": energy
        })

    return jsonify(data)

# ---------- DEVICES ----------

@api_bp.route("/devices")
def devices():
    return jsonify([
        dict(d) for d in ZakaDatabaseManager.get_devices()
    ])

@api_bp.route("/device/<int:device_id>/toggle", methods=["POST"])
def toggle_device(device_id):
    device = ZakaDatabaseManager.get_device(device_id)
    channel = ZakaDatabaseManager.get_channel(device["channel_id"])

    new_state = 0 if channel["state"] else 1
    OutputController.set_output(channel["id"], new_state)

    socketio.emit("device_update", {
        "device_id": device_id,
        "state": new_state
    })

    return jsonify({"success": True, "state": new_state})
