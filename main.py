# main.py
import signal
import sys
import time

from database.db_manager import ZakaDatabaseManager
from core.gpio_manager import GPIOManager
from core.input_listener import InputListener
from api.app import create_app, socketio


running = True


def signal_handler(sig, frame):
    global running
    print("\n🛑 Arrêt de Zakanet...")
    GPIOManager.cleanup()
    running = False
    sys.exit(0)


def main():
    # Gestion arrêt propre (CTRL+C, systemd)
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # 🔹 Initialisation GPIO
    channels = ZakaDatabaseManager.get_all_channels()
    switches = ZakaDatabaseManager.get_switches()

    GPIOManager.init_gpio(channels)
    InputListener.attach_listeners(switches)

    print("🔌 GPIO initialisé")

    # 🔹 Lancement API
    app = create_app()

    print("🌐 API Zakanet démarrée sur http://0.0.0.0:5000")

    socketio.run(
        app,
        host="0.0.0.0",
        port=5000,
        debug=False
    )


if __name__ == "__main__":
    main()
