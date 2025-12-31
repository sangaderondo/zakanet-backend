# core/input_listener.py
import RPi.GPIO as GPIO
from database.db_manager import ZakaDatabaseManager
from core.output_controller import OutputController

class InputListener:

    @staticmethod
    def attach_listeners(switches):
        for sw in switches:
            pin = sw["gpio_pin"]
            if not pin:
                continue

            GPIO.add_event_detect(
                pin,
                GPIO.BOTH,
                callback=lambda channel, s=sw: InputListener.handle_event(s),
                bouncetime=200
            )

    @staticmethod
    def handle_event(switch):
        device_id = switch["device_id"]
        sw_type = switch["switch_type"]

        device = ZakaDatabaseManager.get_device(device_id)
        channel_id = device["channel_id"]

        if sw_type == "toggle":
            ch = ZakaDatabaseManager.get_channel(channel_id)
            new_state = 0 if ch["state"] else 1
            OutputController.set_output(channel_id, new_state)

        elif sw_type == "push":
            ch = ZakaDatabaseManager.get_channel(channel_id)
            OutputController.set_output(channel_id, 1)
            OutputController.set_output(channel_id, 0)
