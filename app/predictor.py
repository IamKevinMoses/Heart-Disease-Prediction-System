import os
import pickle

import pandas as pd


# Exact feature order used when training the model.
FEATURE_NAMES = [
    "Age",
    "Sex",
    "Chest pain type",
    "BP",
    "Cholesterol",
    "FBS over 120",
    "EKG results",
    "Max HR",
    "Exercise angina",
    "ST depression",
    "Slope of ST",
    "Number of vessels fluro",
    "Thallium"
]


def get_model_path():
    """
    Returns the absolute path to the trained XGBoost model.
    """

    project_root = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            ".."
        )
    )

    return os.path.join(
        project_root,
        "models",
        "tuned_xgboost.pkl"
    )


def load_model():
    """
    Loads the trained model from the models directory.
    """

    model_path = get_model_path()

    if not os.path.exists(model_path):
        raise FileNotFoundError(
            "The trained model could not be found at: "
            f"{model_path}"
        )

    with open(model_path, "rb") as model_file:
        model = pickle.load(model_file)

    return model


def prepare_input(form):
    """
    Converts form values into a one-row DataFrame using the exact
    feature names and order expected by the trained model.
    """

    input_data = {
        "Age": int(form.age.data),
        "Sex": int(form.sex.data),
        "Chest pain type": int(
            form.chest_pain_type.data
        ),
        "BP": int(form.blood_pressure.data),
        "Cholesterol": int(
            form.cholesterol.data
        ),
        "FBS over 120": int(
            form.fasting_blood_sugar.data
        ),
        "EKG results": int(
            form.resting_ecg.data
        ),
        "Max HR": int(
            form.maximum_heart_rate.data
        ),
        "Exercise angina": int(
            form.exercise_angina.data
        ),
        "ST depression": float(
            form.st_depression.data
        ),
        "Slope of ST": int(
            form.st_slope.data
        ),
        "Number of vessels fluro": int(
            form.number_of_vessels.data
        ),
        "Thallium": int(
            form.thallium.data
        )
    }

    input_dataframe = pd.DataFrame(
        [input_data],
        columns=FEATURE_NAMES
    )

    return input_dataframe


def determine_risk_level(probability):
    """
    Converts the probability of heart-disease presence into a
    user-friendly risk level.
    """

    if probability < 0.35:
        return "Low"

    if probability < 0.65:
        return "Moderate"

    return "High"


def generate_recommendations(
    prediction_value,
    risk_level
):
    """
    Produces general health recommendations based on the model result.

    These recommendations are for decision-support and academic
    purposes and are not a medical diagnosis.
    """

    if prediction_value == 1:
        return [
            (
                "Arrange a consultation with a qualified healthcare "
                "professional for a complete cardiovascular assessment."
            ),
            (
                "Regularly monitor blood pressure, cholesterol and "
                "blood-glucose levels."
            ),
            (
                "Discuss symptoms such as chest pain, breathlessness "
                "or exercise-related discomfort with a doctor."
            ),
            (
                "Follow a balanced diet with reduced saturated fat, "
                "salt and heavily processed foods."
            ),
            (
                "Only begin or change an exercise programme after "
                "receiving appropriate medical advice."
            )
        ]

    if risk_level == "Moderate":
        return [
            (
                "Consider a routine cardiovascular check-up, "
                "particularly when symptoms or family history are present."
            ),
            (
                "Monitor blood pressure, cholesterol and fasting "
                "blood-sugar levels."
            ),
            (
                "Maintain regular physical activity appropriate for "
                "your health condition."
            ),
            (
                "Maintain a balanced diet and healthy body weight."
            )
        ]

    return [
        (
            "Continue maintaining a heart-healthy diet and an active "
            "lifestyle."
        ),
        (
            "Attend routine medical check-ups and monitor important "
            "cardiovascular measurements."
        ),
        (
            "Avoid smoking and limit other behaviours associated with "
            "cardiovascular risk."
        ),
        (
            "Seek professional medical advice if concerning symptoms "
            "develop."
        )
    ]


def predict_heart_disease(form):
    """
    Runs the model and returns the prediction information.
    """

    model = load_model()
    input_dataframe = prepare_input(form)

    prediction_value = int(
        model.predict(input_dataframe)[0]
    )

    probabilities = model.predict_proba(
        input_dataframe
    )[0]

    heart_disease_probability = float(
        probabilities[1]
    )

    prediction_label = (
        "Heart Disease Present"
        if prediction_value == 1
        else "Heart Disease Absent"
    )

    risk_level = determine_risk_level(
        heart_disease_probability
    )

    recommendations = generate_recommendations(
        prediction_value,
        risk_level
    )

    return {
        "prediction_value": prediction_value,
        "prediction_label": prediction_label,
        "probability": heart_disease_probability,
        "probability_percentage": round(
            heart_disease_probability * 100,
            2
        ),
        "risk_level": risk_level,
        "recommendations": recommendations,
        "input_dataframe": input_dataframe
    }