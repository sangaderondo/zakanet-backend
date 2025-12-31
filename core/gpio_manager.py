# core/gpio_manager.py
import RPi.GPIO as GPIO

class GPIOManager:
    BCM = GPIO.BCM

    @staticmethod
    def init_gpio(channels):
        GPIO.setmode(GPIOManager.BCM)
        GPIO.setwarnings(False)

        for ch in channels:
            pin = ch.get("gpio_pin")
            if pin is None or not ch.get("enabled", 1):
                continue

            if ch["direction"] == "output":
                # 🔒 SAFE INIT : état défini AVANT toute autre action
                GPIO.setup(
                    pin,
                    GPIO.OUT,
                    initial=GPIO.HIGH   # relais OFF
                )

            elif ch["direction"] == "input":
                GPIO.setup(
                    pin,
                    GPIO.IN,
                    pull_up_down=GPIO.PUD_UP
                )

        print("✅ GPIO initialisé (safe mode)")

    @staticmethod
    def set_output(channel_id, state):
        ch = ZakaDatabaseManager.get_channel(channel_id)

        if not ch or ch["direction"] != "output":
            raise Exception("Invalid channel")

        pin = ch["gpio_pin"]

        GPIO.output(pin, GPIO.HIGH if state else GPIO.LOW)

        ZakaDatabaseManager.update_channel_state(channel_id, state)    

    @staticmethod
    def cleanup():
        GPIO.cleanup()
        print("🧹 GPIO nettoyés")
