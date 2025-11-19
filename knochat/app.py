from flask import Flask
from flask_appbuilder import SQLA, AppBuilder
from knochat.api.info import InfoRestApi
from knochat.api.upload import UploadRestApi
from knochat.api.query import QueryRestApi

def create_app() -> Flask:
    app = Flask(__name__)

    db = SQLA(app)

    appbuilder = AppBuilder(app, db.session)

    appbuilder.add_api(InfoRestApi)
    appbuilder.add_api(UploadRestApi)
    appbuilder.add_api(QueryRestApi)

    return app