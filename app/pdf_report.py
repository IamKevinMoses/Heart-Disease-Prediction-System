from io import BytesIO
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)


def get_recommendations(risk_level):
    """Return recommendations based on the predicted risk level."""

    if risk_level == "High":
        return [
            "Consult a qualified healthcare professional or cardiologist as soon as possible.",
            "Monitor blood pressure and cholesterol levels regularly.",
            "Follow a balanced, heart-healthy diet with reduced salt and saturated fat.",
            "Avoid smoking and excessive alcohol consumption.",
            "Perform physical activity only according to professional medical guidance."
        ]

    if risk_level == "Moderate":
        return [
            "Schedule a routine medical examination.",
            "Monitor blood pressure and cholesterol regularly.",
            "Reduce salt, sugar and saturated fat intake.",
            "Maintain a healthy body weight.",
            "Engage in regular physical activity where medically appropriate."
        ]

    return [
        "Continue maintaining a healthy lifestyle.",
        "Participate in regular physical activity.",
        "Maintain a balanced and nutritious diet.",
        "Avoid smoking and excessive alcohol consumption.",
        "Attend routine health screenings."
    ]


def format_sex(value):
    return "Male" if value == 1 else "Female"


def format_yes_no(value):
    return "Yes" if value == 1 else "No"


def format_thallium(value):
    mappings = {
        3: "Normal",
        6: "Fixed Defect",
        7: "Reversible Defect"
    }

    return mappings.get(value, str(value))


def generate_prediction_pdf(prediction):
    """Generate and return a heart disease prediction PDF as BytesIO."""

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title=f"Heart Disease Prediction Report #{prediction.id}"
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=20,
        leading=25,
        textColor=colors.HexColor("#1e3a5f"),
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#64748b"),
        spaceAfter=16
    )

    section_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#1e3a5f"),
        spaceBefore=10,
        spaceAfter=8
    )

    normal_style = ParagraphStyle(
        "ReportNormal",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#334155")
    )

    disclaimer_style = ParagraphStyle(
        "Disclaimer",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=13,
        textColor=colors.HexColor("#64748b"),
        borderColor=colors.HexColor("#cbd5e1"),
        borderWidth=1,
        borderPadding=8,
        backColor=colors.HexColor("#f8fafc")
    )

    story = []

    story.append(
        Paragraph(
            "Heart Disease Prediction Report",
            title_style
        )
    )

    story.append(
        Paragraph(
            "AI-Based Clinical Risk Assessment System",
            subtitle_style
        )
    )

    generated_date = datetime.now().strftime(
        "%d %B %Y, %I:%M %p"
    )

    user_name = "Not available"
    user_email = "Not available"

    if prediction.user:
        user_name = prediction.user.full_name
        user_email = prediction.user.email

    report_information = [
        ["Assessment ID", f"#{prediction.id}"],
        ["Patient/User", user_name],
        ["Email", user_email],
        [
            "Assessment Date",
            prediction.created_at.strftime(
                "%d %B %Y, %I:%M %p"
            )
        ],
        ["Report Generated", generated_date]
    ]

    report_table = Table(
        report_information,
        colWidths=[48 * mm, 112 * mm]
    )

    report_table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (0, -1),
                colors.HexColor("#eaf2f8")
            ),
            (
                "TEXTCOLOR",
                (0, 0),
                (0, -1),
                colors.HexColor("#1e3a5f")
            ),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.HexColor("#cbd5e1")
            ),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
        ])
    )

    story.append(report_table)
    story.append(Spacer(1, 10 * mm))

    story.append(
        Paragraph(
            "Prediction Result",
            section_style
        )
    )

    probability_percentage = (
        prediction.probability * 100
    )

    result_information = [
        ["Prediction", prediction.prediction],
        [
            "Probability",
            f"{probability_percentage:.2f}%"
        ],
        ["Risk Level", prediction.risk_level]
    ]

    result_table = Table(
        result_information,
        colWidths=[48 * mm, 112 * mm]
    )

    risk_background = colors.HexColor("#dcfce7")
    risk_text = colors.HexColor("#166534")

    if prediction.risk_level == "Moderate":
        risk_background = colors.HexColor("#fef3c7")
        risk_text = colors.HexColor("#92400e")

    elif prediction.risk_level == "High":
        risk_background = colors.HexColor("#fee2e2")
        risk_text = colors.HexColor("#991b1b")

    result_table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (0, -1),
                colors.HexColor("#eaf2f8")
            ),
            (
                "BACKGROUND",
                (1, 2),
                (1, 2),
                risk_background
            ),
            (
                "TEXTCOLOR",
                (1, 2),
                (1, 2),
                risk_text
            ),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTNAME", (1, 0), (1, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.HexColor("#cbd5e1")
            ),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
        ])
    )

    story.append(result_table)
    story.append(Spacer(1, 8 * mm))

    story.append(
        Paragraph(
            "Clinical Input Values",
            section_style
        )
    )

    clinical_information = [
        ["Clinical Feature", "Recorded Value"],
        ["Age", str(prediction.age)],
        ["Sex", format_sex(prediction.sex)],
        [
            "Chest Pain Type",
            str(prediction.chest_pain_type)
        ],
        [
            "Blood Pressure",
            f"{prediction.blood_pressure} mmHg"
        ],
        [
            "Cholesterol",
            f"{prediction.cholesterol} mg/dL"
        ],
        [
            "Fasting Blood Sugar Over 120",
            format_yes_no(
                prediction.fasting_blood_sugar
            )
        ],
        [
            "Resting ECG Result",
            str(prediction.resting_ecg)
        ],
        [
            "Maximum Heart Rate",
            str(prediction.maximum_heart_rate)
        ],
        [
            "Exercise-Induced Angina",
            format_yes_no(
                prediction.exercise_angina
            )
        ],
        [
            "ST Depression",
            str(prediction.st_depression)
        ],
        [
            "Slope of ST",
            str(prediction.st_slope)
        ],
        [
            "Number of Vessels",
            str(prediction.number_of_vessels)
        ],
        [
            "Thallium Result",
            format_thallium(prediction.thallium)
        ]
    ]

    clinical_table = Table(
        clinical_information,
        colWidths=[80 * mm, 80 * mm],
        repeatRows=1
    )

    clinical_table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#1e3a5f")
            ),
            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            (
                "ROWBACKGROUNDS",
                (0, 1),
                (-1, -1),
                [
                    colors.white,
                    colors.HexColor("#f8fafc")
                ]
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.HexColor("#cbd5e1")
            ),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
        ])
    )

    story.append(clinical_table)
    story.append(Spacer(1, 8 * mm))

    story.append(
        Paragraph(
            "Recommendations",
            section_style
        )
    )

    recommendations = get_recommendations(
        prediction.risk_level
    )

    for number, recommendation in enumerate(
        recommendations,
        start=1
    ):
        story.append(
            Paragraph(
                f"{number}. {recommendation}",
                normal_style
            )
        )

        story.append(Spacer(1, 2 * mm))

    story.append(Spacer(1, 6 * mm))

    story.append(
        Paragraph(
            "Medical Disclaimer",
            section_style
        )
    )

    story.append(
        Paragraph(
            "This report was generated using an artificial "
            "intelligence-based prediction model for educational "
            "and decision-support purposes. It does not provide a "
            "medical diagnosis and must not replace consultation, "
            "examination or treatment by a qualified healthcare "
            "professional.",
            disclaimer_style
        )
    )

    document.build(story)

    buffer.seek(0)

    return buffer