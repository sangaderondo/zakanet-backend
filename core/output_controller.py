# core/output_controller.py
import RPi.GPIO as GPIO
from database.db_manager import ZakaDatabaseManager

class OutputController:

    @staticmethod
    def set_output(channel_id: int, state: int):
        ch = ZakaDatabaseManager.get_channel(channel_id)
        if not ch or ch["direction"] != "output":
            return

        GPIO.output(ch["gpio_pin"], GPIO.HIGH if state else GPIO.LOW)

        # Mise à jour DB + runtime
        ZakaDatabaseManager.update_channel_state(channel_id, state)
