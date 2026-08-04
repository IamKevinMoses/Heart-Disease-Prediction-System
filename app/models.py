from datetime import datetime, timezone

from flask_login import UserMixin
from zoneinfo import ZoneInfo
from app import db, login_manager


@login_manager.user_loader
def load_user(user_id):
    """
    Reload the logged-in user from the database.
    """
    return db.session.get(User, int(user_id))


class User(UserMixin, db.Model):
    """
    Stores registered user and administrator accounts.
    """

    __tablename__ = "users"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    first_name = db.Column(
        db.String(50),
        nullable=False
    )

    last_name = db.Column(
        db.String(50),
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False,
        index=True
    )

    password = db.Column(
        db.String(255),
        nullable=False
    )

    security_question = db.Column(
        db.String(255),
        nullable=False
    )

    security_answer = db.Column(
        db.String(255),
        nullable=False
    )

    user_type = db.Column(
        db.String(20),
        nullable=False,
        default="user"
    )

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    predictions = db.relationship(
        "Prediction",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy=True
    )

    @property
    def full_name(self):
        """
        Returns the user's complete name.
        """
        return f"{self.first_name} {self.last_name}"

    @property
    def is_admin(self):
        """
        Returns True when the account is an administrator.
        """
        return self.user_type == "admin"

    def __repr__(self):
        return f"<User {self.email}>"


class Prediction(db.Model):
    """
    Stores each heart-disease prediction made by a user.
    """

    __tablename__ = "predictions"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    # Clinical input values
    age = db.Column(
        db.Integer,
        nullable=False
    )

    sex = db.Column(
        db.Integer,
        nullable=False
    )

    chest_pain_type = db.Column(
        db.Integer,
        nullable=False
    )

    blood_pressure = db.Column(
        db.Integer,
        nullable=False
    )

    cholesterol = db.Column(
        db.Integer,
        nullable=False
    )

    fasting_blood_sugar = db.Column(
        db.Integer,
        nullable=False
    )

    resting_ecg = db.Column(
        db.Integer,
        nullable=False
    )

    maximum_heart_rate = db.Column(
        db.Integer,
        nullable=False
    )

    exercise_angina = db.Column(
        db.Integer,
        nullable=False
    )

    st_depression = db.Column(
        db.Float,
        nullable=False
    )

    st_slope = db.Column(
        db.Integer,
        nullable=False
    )

    number_of_vessels = db.Column(
        db.Integer,
        nullable=False
    )

    thallium = db.Column(
        db.Integer,
        nullable=False
    )

    # Prediction output values
    prediction = db.Column(
        db.String(30),
        nullable=False
    )

    probability = db.Column(
        db.Float,
        nullable=False
    )

    risk_level = db.Column(
        db.String(30),
        nullable=False
    )

    created_at = db.Column(
    db.DateTime,
    nullable=False,
    default=lambda: datetime.now(
        ZoneInfo("Asia/Colombo")
    )
)

    user = db.relationship(
        "User",
        back_populates="predictions"
    )

    def __repr__(self):
        return (
            f"<Prediction id={self.id}, "
            f"user_id={self.user_id}, "
            f"prediction={self.prediction}>"
        )