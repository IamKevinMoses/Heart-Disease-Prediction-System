import os


class Config:
    """
    Main Flask application configuration.
    """

    BASE_DIR = os.path.abspath(
        os.path.dirname(__file__)
    )

    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "heart-disease-project-secret-key"
    )

    SQLALCHEMY_DATABASE_URI = (
        "sqlite:///"
        + os.path.join(
            BASE_DIR,
            "instance",
            "database.db"
        )
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False