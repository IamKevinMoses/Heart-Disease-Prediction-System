from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    session,
    url_for
)

from flask_login import (
    current_user,
    login_required,
    login_user,
    logout_user
)

from app import bcrypt, db
from app.forms import (
    ForgotPasswordForm,
    LoginForm,
    PredictionForm,
    RegistrationForm,
    ResetPasswordForm,
    SecurityAnswerForm
)
from app.models import Prediction, User
from app.predictor import predict_heart_disease
from flask import abort, render_template
from flask_login import current_user, login_required
from app.models import User, Prediction
from flask import send_file
from app.pdf_report import generate_prediction_pdf
from flask import request, abort, render_template
from sqlalchemy import func, or_
from datetime import datetime

main = Blueprint("main", __name__)


# =========================================================
# Home and About
# =========================================================

@main.route("/")
def home():
    return render_template("index.html")


@main.route("/about")
def about():
    return render_template("about.html")


# =========================================================
# Registration
# =========================================================

@main.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    form = RegistrationForm()

    if form.validate_on_submit():
        normalized_email = form.email.data.strip().lower()

        existing_user = User.query.filter_by(
            email=normalized_email
        ).first()

        if existing_user:
            flash(
                "An account already exists with this email address.",
                "danger"
            )

            return render_template(
                "register.html",
                form=form
            )

        hashed_password = bcrypt.generate_password_hash(
            form.password.data
        ).decode("utf-8")

        normalized_answer = (
            form.security_answer.data
            .strip()
            .lower()
        )

        hashed_security_answer = bcrypt.generate_password_hash(
            normalized_answer
        ).decode("utf-8")

        # Count the existing registered users.
        existing_user_count = User.query.count()

        # The first registered account becomes the administrator.
        if existing_user_count == 0:
            assigned_user_type = "admin"
        else:
            assigned_user_type = "user"

        new_user = User(
            first_name=form.first_name.data.strip(),
            last_name=form.last_name.data.strip(),
            email=normalized_email,
            password=hashed_password,
            security_question=form.security_question.data,
            security_answer=hashed_security_answer,
            user_type=assigned_user_type
        )

        db.session.add(new_user)
        db.session.commit()

        if assigned_user_type == "admin":
            flash(
                "The first account was created successfully "
                "as the system administrator.",
                "success"
            )
        else:
            flash(
                "Your user account was created successfully. "
                "You can now log in.",
                "success"
            )

        return redirect(url_for("main.login"))

    return render_template(
        "register.html",
        form=form
    )


# =========================================================
# Login and Logout
# =========================================================

@main.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        if current_user.user_type == "admin":
            return redirect(
                url_for("main.admin_dashboard")
            )

        return redirect(url_for("main.dashboard"))

    form = LoginForm()

    if form.validate_on_submit():
        normalized_email = form.email.data.strip().lower()

        user = User.query.filter_by(
            email=normalized_email
        ).first()

        password_is_correct = (
            user
            and bcrypt.check_password_hash(
                user.password,
                form.password.data
            )
        )

        if password_is_correct:
            login_user(user)

            flash(
                f"Welcome back, {user.first_name}.",
                "success"
            )

            if user.user_type == "admin":
                return redirect(
                    url_for("main.admin_dashboard")
                )

            return redirect(
                url_for("main.dashboard")
            )

        flash(
            "The email address or password is incorrect.",
            "danger"
        )

    return render_template(
        "login.html",
        form=form
    )


@main.route("/logout")
@login_required
def logout():
    logout_user()

    flash(
        "You have been logged out successfully.",
        "success"
    )

    return redirect(url_for("main.home"))


# =========================================================
# Forgot Password
# =========================================================

@main.route(
    "/forgot-password",
    methods=["GET", "POST"]
)
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    form = ForgotPasswordForm()

    if form.validate_on_submit():
        normalized_email = form.email.data.strip().lower()

        user = User.query.filter_by(
            email=normalized_email
        ).first()

        if not user:
            flash(
                "No account was found with that email address.",
                "danger"
            )

            return render_template(
                "forgot_password.html",
                form=form
            )

        session["password_reset_user_id"] = user.id
        session["password_reset_verified"] = False

        return redirect(
            url_for("main.verify_security_answer")
        )

    return render_template(
        "forgot_password.html",
        form=form
    )


@main.route(
    "/verify-security-answer",
    methods=["GET", "POST"]
)
def verify_security_answer():
    user_id = session.get(
        "password_reset_user_id"
    )

    if not user_id:
        flash(
            "Please begin the password recovery process again.",
            "warning"
        )

        return redirect(
            url_for("main.forgot_password")
        )

    user = db.session.get(User, user_id)

    if not user:
        session.pop(
            "password_reset_user_id",
            None
        )

        session.pop(
            "password_reset_verified",
            None
        )

        flash(
            "The password recovery request is no longer valid.",
            "danger"
        )

        return redirect(
            url_for("main.forgot_password")
        )

    form = SecurityAnswerForm()

    if form.validate_on_submit():
        normalized_answer = (
            form.security_answer.data
            .strip()
            .lower()
        )

        answer_is_correct = bcrypt.check_password_hash(
            user.security_answer,
            normalized_answer
        )

        if answer_is_correct:
            session["password_reset_verified"] = True

            flash(
                "Security answer verified. "
                "Create a new password.",
                "success"
            )

            return redirect(
                url_for("main.reset_password")
            )

        flash(
            "The security answer is incorrect.",
            "danger"
        )

    return render_template(
        "verify_security.html",
        form=form,
        security_question=user.security_question
    )


@main.route(
    "/reset-password",
    methods=["GET", "POST"]
)
def reset_password():
    user_id = session.get(
        "password_reset_user_id"
    )

    reset_verified = session.get(
        "password_reset_verified",
        False
    )

    if not user_id or not reset_verified:
        flash(
            "Please verify your security answer first.",
            "warning"
        )

        return redirect(
            url_for("main.forgot_password")
        )

    user = db.session.get(User, user_id)

    if not user:
        session.pop(
            "password_reset_user_id",
            None
        )

        session.pop(
            "password_reset_verified",
            None
        )

        flash(
            "The password recovery request is no longer valid.",
            "danger"
        )

        return redirect(
            url_for("main.forgot_password")
        )

    form = ResetPasswordForm()

    if form.validate_on_submit():
        user.password = bcrypt.generate_password_hash(
            form.password.data
        ).decode("utf-8")

        db.session.commit()

        session.pop(
            "password_reset_user_id",
            None
        )

        session.pop(
            "password_reset_verified",
            None
        )

        flash(
            "Your password was reset successfully. "
            "You can now log in.",
            "success"
        )

        return redirect(
            url_for("main.login")
        )

    return render_template(
        "reset_password.html",
        form=form
    )


# =========================================================
# User Dashboard
# =========================================================

@main.route("/dashboard")
@login_required
def dashboard():
    return render_template(
        "dashboard.html"
    )


# =========================================================
# Prediction and History
# =========================================================

@main.route(
    "/prediction",
    methods=["GET", "POST"]
)
@login_required
def prediction():
    form = PredictionForm()

    if form.validate_on_submit():
        try:
            result = predict_heart_disease(form)

            new_prediction = Prediction(
                user_id=current_user.id,
                age=form.age.data,
                sex=int(form.sex.data),
                chest_pain_type=int(
                    form.chest_pain_type.data
                ),
                blood_pressure=(
                    form.blood_pressure.data
                ),
                cholesterol=form.cholesterol.data,
                fasting_blood_sugar=int(
                    form.fasting_blood_sugar.data
                ),
                resting_ecg=int(
                    form.resting_ecg.data
                ),
                maximum_heart_rate=(
                    form.maximum_heart_rate.data
                ),
                exercise_angina=int(
                    form.exercise_angina.data
                ),
                st_depression=(
                    form.st_depression.data
                ),
                st_slope=int(
                    form.st_slope.data
                ),
                number_of_vessels=int(
                    form.number_of_vessels.data
                ),
                thallium=int(
                    form.thallium.data
                ),
                prediction=(
                    result["prediction_label"]
                ),
                probability=result["probability"],
                risk_level=result["risk_level"]
            )

            db.session.add(new_prediction)
            db.session.commit()

            return render_template(
                "prediction_result.html",
                result=result,
                prediction_record=new_prediction
            )

        except FileNotFoundError as error:
            db.session.rollback()

            flash(
                str(error),
                "danger"
            )

        except Exception as error:
            db.session.rollback()

            print(
                "Prediction error:",
                error
            )

            flash(
                "The prediction could not be completed. "
                "Please check the model file and input "
                "configuration.",
                "danger"
            )

    return render_template(
        "prediction.html",
        form=form
    )

@main.route("/history")
@login_required
def history():
    predictions = (
        Prediction.query
        .filter_by(user_id=current_user.id)
        .order_by(Prediction.created_at.desc())
        .all()
    )

    return render_template(
        "history.html",
        predictions=predictions
    )

@main.route("/history/<int:prediction_id>")
@login_required
def prediction_details(prediction_id):

    prediction = Prediction.query.filter_by(
        id=prediction_id,
        user_id=current_user.id
    ).first_or_404()

    recommendations = []

    if prediction.risk_level == "High":
        recommendations = [
            "Consult a cardiologist as soon as possible.",
            "Maintain a heart-healthy diet.",
            "Exercise only under medical advice.",
            "Take prescribed medication regularly.",
            "Monitor blood pressure and cholesterol."
        ]

    elif prediction.risk_level == "Moderate":
        recommendations = [
            "Schedule a routine medical check-up.",
            "Exercise regularly.",
            "Reduce salt and saturated fat intake.",
            "Monitor blood pressure periodically.",
            "Maintain a healthy body weight."
        ]

    else:
        recommendations = [
            "Continue a healthy lifestyle.",
            "Exercise regularly.",
            "Eat a balanced diet.",
            "Avoid smoking.",
            "Attend regular health screenings."
        ]

    return render_template(
        "prediction_details.html",
        prediction=prediction,
        recommendations=recommendations
    )

# =========================================================
# Admin Dashboard
# =========================================================

@main.route("/admin")
@login_required
def admin_dashboard():
    """
    Display administrative statistics, recent predictions,
    risk-distribution chart data, and monthly prediction data.
    """

    if not current_user.is_admin:
        abort(403)

    # Overall statistics
    total_users = User.query.count()
    total_predictions = Prediction.query.count()

    # Risk-level statistics
    high_risk_count = Prediction.query.filter_by(
        risk_level="High"
    ).count()

    moderate_risk_count = Prediction.query.filter_by(
        risk_level="Moderate"
    ).count()

    low_risk_count = Prediction.query.filter_by(
        risk_level="Low"
    ).count()

    # Data used by the risk-distribution chart
    risk_chart_labels = [
        "High",
        "Moderate",
        "Low"
    ]

    risk_chart_values = [
        high_risk_count,
        moderate_risk_count,
        low_risk_count
    ]

    # Five newest prediction records
    recent_predictions = (
        Prediction.query
        .order_by(Prediction.created_at.desc())
        .limit(5)
        .all()
    )

    # Monthly prediction totals
    monthly_predictions = (
        db.session.query(
            func.strftime(
                "%Y-%m",
                Prediction.created_at
            ).label("month"),
            func.count(
                Prediction.id
            ).label("prediction_count")
        )
        .group_by(
            func.strftime(
                "%Y-%m",
                Prediction.created_at
            )
        )
        .order_by(
            func.strftime(
                "%Y-%m",
                Prediction.created_at
            )
        )
        .all()
    )

    month_labels = []
    month_values = []

    for month, count in monthly_predictions:
        if month:
            month_date = datetime.strptime(
                month,
                "%Y-%m"
            )

            month_labels.append(
                month_date.strftime("%b %Y")
            )

            month_values.append(count)

    return render_template(
        "admin_dashboard.html",

        total_users=total_users,
        total_predictions=total_predictions,

        high_risk=high_risk_count,
        moderate_risk=moderate_risk_count,
        low_risk=low_risk_count,

        risk_chart_labels=risk_chart_labels,
        risk_chart_values=risk_chart_values,

        month_labels=month_labels,
        month_values=month_values,

        recent_predictions=recent_predictions
    )

@main.route("/admin/users")
@login_required
def admin_users():
    """
    Display all registered users for administrators.
    """

    if not current_user.is_admin:
        abort(403)

    users = (
        User.query
        .order_by(User.created_at.desc())
        .all()
    )

    return render_template(
        "admin_users.html",
        users=users
    )

@main.route("/admin/predictions")
@login_required
def admin_predictions():
    """
    Display all prediction records with optional
    search and risk-level filtering.
    """

    if not current_user.is_admin:
        abort(403)

    search = request.args.get(
        "search",
        ""
    ).strip()

    risk = request.args.get(
        "risk",
        ""
    ).strip()

    valid_risk_levels = {
        "High",
        "Moderate",
        "Low"
    }

    query = (
        Prediction.query
        .join(
            User,
            Prediction.user_id == User.id
        )
    )

    if search:
        search_conditions = [
            User.first_name.ilike(
                f"%{search}%"
            ),
            User.last_name.ilike(
                f"%{search}%"
            ),
            User.email.ilike(
                f"%{search}%"
            ),
            Prediction.prediction.ilike(
                f"%{search}%"
            ),
            Prediction.risk_level.ilike(
                f"%{search}%"
            ),
            (
                User.first_name + " " + User.last_name
            ).ilike(
                f"%{search}%"
            )
        ]

        if search.isdigit():
            search_conditions.append(
                Prediction.id == int(search)
            )

        query = query.filter(
            or_(*search_conditions)
        )

    if risk in valid_risk_levels:
        query = query.filter(
            Prediction.risk_level == risk
        )

    predictions = (
        query
        .order_by(
            Prediction.created_at.desc()
        )
        .all()
    )

    return render_template(
        "admin_predictions.html",
        predictions=predictions,
        search=search,
        risk=risk
    )

@main.route("/admin/predictions/<int:prediction_id>")
@login_required
def admin_prediction_details(prediction_id):

    if not current_user.is_admin:
        abort(403)

    prediction = Prediction.query.get_or_404(
        prediction_id
    )

    recommendations = []

    if prediction.risk_level == "High":
        recommendations = [
            "Consult a cardiologist as soon as possible.",
            "Monitor blood pressure and cholesterol.",
            "Follow a heart-healthy diet.",
            "Exercise only under medical guidance.",
            "Avoid smoking and excessive alcohol intake."
        ]

    elif prediction.risk_level == "Moderate":
        recommendations = [
            "Schedule a routine medical check-up.",
            "Monitor blood pressure regularly.",
            "Reduce salt and saturated fat intake.",
            "Maintain a healthy body weight.",
            "Engage in regular physical activity."
        ]

    else:
        recommendations = [
            "Continue maintaining a healthy lifestyle.",
            "Exercise regularly.",
            "Eat a balanced diet.",
            "Avoid smoking.",
            "Attend regular health screenings."
        ]

    return render_template(
        "admin_prediction_details.html",
        prediction=prediction,
        recommendations=recommendations
    )

@main.route(
    "/predictions/<int:prediction_id>/download"
)
@login_required
def download_prediction_pdf(prediction_id):

    prediction = Prediction.query.get_or_404(
        prediction_id
    )

    # A normal user can download only their own report.
    # An administrator can download any report.
    if (
        prediction.user_id != current_user.id
        and not current_user.is_admin
    ):
        abort(403)

    pdf_buffer = generate_prediction_pdf(
        prediction
    )

    filename = (
        f"heart_disease_report_"
        f"{prediction.id}.pdf"
    )

    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=filename,
        mimetype="application/pdf"
    )