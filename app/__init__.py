from flask import Flask
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

from config import Config


db = SQLAlchemy()
bcrypt = Bcrypt()
login_manager = LoginManager()
csrf = CSRFProtect()


def create_app():
    """
    Application factory used to create and configure the Flask application.
    """

    app = Flask(__name__)

    app.config.from_object(Config)

    # Connect Flask extensions to the application.
    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    # Flask-Login configuration.
    login_manager.login_view = "main.login"
    login_manager.login_message = (
        "Please log in to access this page."
    )
    login_manager.login_message_category = "warning"

    # Import and register the application's Blueprint.
    from app.routes import main

    app.register_blueprint(main)

    # Import models before creating database tables.
    with app.app_context():
        from app import models

        db.create_all()

    return app