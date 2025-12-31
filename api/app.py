# api/app.py
from flask import Flask
from flask_socketio import SocketIO

socketio = SocketIO(cors_allowed_origins="*")

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "zakanet-secret"

    from api.routes import api_bp
    app.register_blueprint(api_bp, url_prefix="/api")

    socketio.init_app(app)
    return app
