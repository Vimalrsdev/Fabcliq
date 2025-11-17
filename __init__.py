"""
------------------------
JFSL REST module
The Flask factory module for the JFSL REST project.
------------------------
Coded by: Krishna Prasad K
© Jyothy Fabricare Services LTD.
------------------------
"""
import werkzeug

werkzeug.cached_property = werkzeug.utils.cached_property
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
# from flask_login import LoginManager
from jfsl.settings.project_settings import CURRENT_ENV

db = SQLAlchemy()


# login_manager = LoginManager()


def create_app():
    """
    Function to create a Flask application object.
    @return:
    """
    # create and configure the app
    app = Flask(__name__, instance_relative_config=True)

    if CURRENT_ENV == 'development':
        app.config.from_object('config.DevelopmentConfig')
    elif CURRENT_ENV == 'production':
        app.config.from_object('config.ProductionConfig')
    else:
        # default is development
        app.config.from_object('config.DevelopmentConfig')

    @app.route('/')
    def index():
        # return 'API root URL'
        # return render_template("main.html")
        return "API Root URL"

    register_extensions(app)

    register_blueprints(app)

    register_error_handlers(app)

    return app


def register_extensions(app):
    """
    Function to register the Flask extensions
    @param app: Flask application object
    """

    db.init_app(app)

    # login_manager.init_app(app)


def register_blueprints(app):
    """
    Function to register Flask blueprints
    @param app: Flask application object
    """
    from jfsl.blueprints.api.garment_photo_uploader.controller import garment_rest_blueprint
    app.register_blueprint(garment_rest_blueprint)


def register_error_handlers(app):
    """
    Function to register Flask error handlers.
    @param app: Flask application object
    """
    from jfsl.generic.error_handlers import handle_401, handle_404, handle_405, handle_500

    app.register_error_handler(401, handle_401)
    app.register_error_handler(404, handle_404)
    app.register_error_handler(405, handle_405)
    # If the PROPAGATE_EXCEPTION is False, Flask will treat it as internal server error including exceptions.
    # The following method will only be called when PROPAGATE_EXCEPTION is False.
    # app.register_error_handler(500, handle_500)
    # If PROPAGATE_EXCEPTION is True, Flask will treat it as exception and call the following method
    # The following method will be called when PROPAGATE_EXCEPTION is True or False
    app.register_error_handler(Exception, handle_500)
