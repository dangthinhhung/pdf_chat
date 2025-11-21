from flask import Flask
from knochat.api.routes import api_bp
from knochat.utils.logging import setup_logging
from configs.settings import settings
from waitress import serve

setup_logging()

def create_app():
    app = Flask(__name__)
    app.register_blueprint(api_bp)
    return app

if __name__ == '__main__':
    app = create_app()
    print(f"Starting server on {settings.HOST}:{settings.PORT} (Debug={settings.DEBUG})")
    
    if settings.DEBUG:
        app.run(host=settings.HOST, port=settings.PORT, debug=True)
    else:
        serve(app, host=settings.HOST, port=settings.PORT)