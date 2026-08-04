from flask_wtf import FlaskForm

from wtforms import (
    PasswordField,
    SelectField,
    StringField,
    FloatField,
    IntegerField,
    RadioField,
    SubmitField
)

from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    NumberRange,
    Length
)


SECURITY_QUESTIONS = [
    (
        "",
        "Select a security question"
    ),
    (
        "What is the name of your first school?",
        "What is the name of your first school?"
    ),
    (
        "What city were you born in?",
        "What city were you born in?"
    ),
    (
        "What is the name of your first pet?",
        "What is the name of your first pet?"
    ),
    (
        "What is your favourite food?",
        "What is your favourite food?"
    ),
    (
        "What is your mother's maiden name?",
        "What is your mother's maiden name?"
    )
]


class RegistrationForm(FlaskForm):
    first_name = StringField(
        "First Name",
        validators=[
            DataRequired(),
            Length(min=2, max=100)
        ]
    )

    last_name = StringField(
        "Last Name",
        validators=[
            DataRequired(),
            Length(min=2, max=100)
        ]
    )

    email = StringField(
        "Email Address",
        validators=[
            DataRequired(),
            Email(),
            Length(max=150)
        ]
    )

    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
            Length(
                min=8,
                message="Password must contain at least 8 characters."
            )
        ]
    )

    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(),
            EqualTo(
                "password",
                message="Passwords must match."
            )
        ]
    )

    security_question = SelectField(
        "Security Question",
        choices=SECURITY_QUESTIONS,
        validators=[DataRequired()]
    )

    security_answer = StringField(
        "Security Answer",
        validators=[
            DataRequired(),
            Length(min=2, max=150)
        ]
    )

    submit = SubmitField("Create Account")


class LoginForm(FlaskForm):
    email = StringField(
        "Email Address",
        validators=[
            DataRequired(),
            Email()
        ]
    )

    password = PasswordField(
        "Password",
        validators=[DataRequired()]
    )

    submit = SubmitField("Login")


class ForgotPasswordForm(FlaskForm):
    email = StringField(
        "Registered Email Address",
        validators=[
            DataRequired(),
            Email()
        ]
    )

    submit = SubmitField("Continue")


class SecurityAnswerForm(FlaskForm):
    security_answer = StringField(
        "Security Answer",
        validators=[
            DataRequired(),
            Length(min=2, max=150)
        ]
    )

    submit = SubmitField("Verify Answer")


class ResetPasswordForm(FlaskForm):
    password = PasswordField(
        "New Password",
        validators=[
            DataRequired(),
            Length(
                min=8,
                message="Password must contain at least 8 characters."
            )
        ]
    )

    confirm_password = PasswordField(
        "Confirm New Password",
        validators=[
            DataRequired(),
            EqualTo(
                "password",
                message="Passwords must match."
            )
        ]
    )

    submit = SubmitField("Reset Password")

class PredictionForm(FlaskForm):
    age = IntegerField(
        "Age",
        validators=[
            DataRequired(),
            NumberRange(
                min=18,
                max=100,
                message="Age must be between 18 and 100."
            )
        ]
    )

    sex = RadioField(
        "Sex",
        choices=[
            ("0", "Female"),
            ("1", "Male")
        ],
        validators=[DataRequired()]
    )

    chest_pain_type = SelectField(
        "Chest Pain Type",
        choices=[
            ("1", "Typical Angina"),
            ("2", "Atypical Angina"),
            ("3", "Non-Anginal Pain"),
            ("4", "Asymptomatic")
        ],
        validators=[DataRequired()]
    )

    blood_pressure = IntegerField(
        "Resting Blood Pressure",
        validators=[
            DataRequired(),
            NumberRange(
                min=70,
                max=250,
                message="Blood pressure must be between 70 and 250."
            )
        ]
    )

    cholesterol = IntegerField(
        "Cholesterol",
        validators=[
            DataRequired(),
            NumberRange(
                min=80,
                max=700,
                message="Cholesterol must be between 80 and 700."
            )
        ]
    )

    fasting_blood_sugar = RadioField(
        "Fasting Blood Sugar Over 120 mg/dL",
        choices=[
            ("0", "No"),
            ("1", "Yes")
        ],
        validators=[DataRequired()]
    )

    resting_ecg = SelectField(
        "Resting ECG Result",
        choices=[
            ("0", "Normal"),
            ("1", "ST-T Wave Abnormality"),
            ("2", "Left Ventricular Hypertrophy")
        ],
        validators=[DataRequired()]
    )

    maximum_heart_rate = IntegerField(
        "Maximum Heart Rate",
        validators=[
            DataRequired(),
            NumberRange(
                min=60,
                max=220,
                message="Maximum heart rate must be between 60 and 220."
            )
        ]
    )

    exercise_angina = RadioField(
        "Exercise-Induced Angina",
        choices=[
            ("0", "No"),
            ("1", "Yes")
        ],
        validators=[DataRequired()]
    )

    st_depression = FloatField(
        "ST Depression",
        validators=[
            DataRequired(),
            NumberRange(
                min=0,
                max=10,
                message="ST depression must be between 0 and 10."
            )
        ]
    )

    st_slope = SelectField(
        "Slope of ST Segment",
        choices=[
            ("1", "Upsloping"),
            ("2", "Flat"),
            ("3", "Downsloping")
        ],
        validators=[DataRequired()]
    )

    number_of_vessels = SelectField(
        "Number of Major Vessels",
        choices=[
            ("0", "0"),
            ("1", "1"),
            ("2", "2"),
            ("3", "3")
        ],
        validators=[DataRequired()]
    )

    thallium = SelectField(
        "Thallium Test Result",
        choices=[
            ("3", "Normal"),
            ("6", "Fixed Defect"),
            ("7", "Reversible Defect")
        ],
        validators=[DataRequired()]
    )

    submit = SubmitField(
        "Predict Heart Disease Risk"
    )
