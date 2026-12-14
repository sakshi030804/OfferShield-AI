
import json
import io
import re
import csv

import joblib
import bcrypt
import mysql.connector
import streamlit as st
import pandas as pd
import plotly.express as px

from pathlib import Path
from datetime import datetime

from reportlab.lib.utils import simpleSplit
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors


# ==========================================
# 1. CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="OfferShield AI",
    page_icon="🛡️",
    layout="wide"
)


# ==========================================
# MYSQL DATABASE CONNECTION
# ==========================================

def get_db_connection():
    try:
        return mysql.connector.connect(
            **st.secrets["mysql"]
        )
    except Exception as error:
        st.error(f"Database connection failed: {error}")
        return None


# ==========================================
# USER AUTHENTICATION FUNCTIONS
# ==========================================

def create_user(name, email, password):

    connection = get_db_connection()

    if connection is None:
        return False, "Database connection failed."

    cursor = connection.cursor()

    try:
        password_hash = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        query = """
            INSERT INTO users (name, email, password_hash)
            VALUES (%s, %s, %s)
        """

        cursor.execute(
            query,
            (name, email, password_hash)
        )

        connection.commit()

        return True, "Account created successfully!"

    except mysql.connector.IntegrityError:
        return False, "Email already registered."

    except Exception as error:
        return False, str(error)

    finally:
        cursor.close()
        connection.close()


def verify_user(email, password):

    connection = get_db_connection()

    if connection is None:
        return None

    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT user_id, name, password_hash
            FROM users
            WHERE email = %s
        """

        cursor.execute(query, (email,))
        user = cursor.fetchone()

        if user and bcrypt.checkpw(
            password.encode("utf-8"),
            user["password_hash"].encode("utf-8")
        ):
            return {
                "user_id": user["user_id"],
                "name": user["name"]
            }

        return None

    finally:
        cursor.close()
        connection.close()


# ==========================================
# USER-SPECIFIC ANALYSIS HISTORY
# ==========================================

def load_user_history(user_id):

    connection = get_db_connection()

    if connection is None:
        return []

    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT *
            FROM analysis_history
            WHERE user_id = %s
            ORDER BY analyzed_at DESC
        """

        cursor.execute(query, (user_id,))
        rows = cursor.fetchall()

        history = []

        for row in rows:

            analyzed_at = row["analyzed_at"]

            if isinstance(analyzed_at, datetime):
                date_time = analyzed_at.strftime(
                    "%d-%m-%Y %I:%M:%S %p"
                )
            else:
                date_time = str(analyzed_at)

            history.append({
                "Date & Time": date_time,
                "Fraud Score": float(row["fraud_score"]),
                "Risk Level": row["risk_level"],
                "Suspicious Indicators": row["suspicious_indicators"],
                "Job Description": row["job_description"],
                "Detected Indicators": json.loads(
                    row["detected_indicators"] or "[]"
                ),
                "Indicator Explanations": json.loads(
                    row["indicator_explanations"] or "{}"
                )
            })

        return history

    except Exception as error:
        st.error(f"History loading failed: {error}")
        return []

    finally:
        cursor.close()
        connection.close()


# ==========================================
# LOGIN AND SIGNUP SCREEN
# ==========================================

if "current_user" not in st.session_state:
    st.session_state.current_user = None

if "analysis_history" not in st.session_state:
    st.session_state.analysis_history = []


if st.session_state.current_user is None:

    st.title("🛡️ OfferShield AI")

    st.subheader(
        "Welcome! Please Login or Create an Account."
    )

    login_tab, signup_tab = st.tabs(
        ["Login", "Sign Up"]
    )

    with login_tab:

        st.subheader("Login to Your Account")

        with st.form("login_form"):

            login_email = st.text_input("Email Address")

            login_password = st.text_input(
                "Password",
                type="password"
            )

            login_button = st.form_submit_button("Login")

            if login_button:

                if login_email.strip() and login_password:

                    user = verify_user(
                        login_email.strip(),
                        login_password
                    )

                    if user:

                        st.session_state.current_user = user

                        st.session_state.analysis_history = (
                            load_user_history(user["user_id"])
                        )

                        st.success("Login successful!")

                        st.rerun()

                    else:
                        st.error("Invalid email or password.")

                else:
                    st.warning(
                        "Please enter email and password."
                    )

    with signup_tab:

        st.subheader("Create a New Account")

        with st.form("signup_form"):

            signup_name = st.text_input("Full Name")

            signup_email = st.text_input("Email Address")

            signup_password = st.text_input(
                "Create Password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            signup_button = st.form_submit_button(
                "Create Account"
            )

            if signup_button:

                if not all([
                    signup_name.strip(),
                    signup_email.strip(),
                    signup_password,
                    confirm_password
                ]):

                    st.warning("Please fill all fields.")

                elif signup_password != confirm_password:

                    st.error("Passwords do not match.")

                else:

                    success, message = create_user(
                        signup_name.strip(),
                        signup_email.strip(),
                        signup_password
                    )

                    if success:

                        st.success(message)

                        st.info(
                            "Please go to the Login tab to sign in."
                        )

                    else:
                        st.error(message)

    st.stop()


# ==========================================
# LOGGED-IN USER SESSION
# ==========================================


else:

    st.info(
        f"Logged in as: {st.session_state.current_user['name']}"
    )

    col1, col2 = st.columns([8, 2])

    with col2:
        if st.button("🚪 Logout", use_container_width=True):

            st.session_state.current_user = None

            st.session_state.analysis_history = []

            st.rerun()

    if "analysis_history" not in st.session_state:

        st.session_state.analysis_history = load_user_history(
            st.session_state.current_user["user_id"]
        )


# ==========================================
# 2. SIDEBAR NAVIGATION
# ==========================================

def go_to_page(selected_page):
    st.session_state["navigation"] = selected_page


st.sidebar.title("🛡️ OfferShield AI")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Analyze Job",
        "Analysis History",
        "About"
    ],
    key="navigation"
)


# ==========================================
# 3. CUSTOM STYLING
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #FFFFFF;
    color: #1F2937;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    color: #173B67 !important;
    font-weight: 700;
}

p, label {
    color: #334155 !important;
}

[data-testid="stSidebar"] {
    background-color: #F1F5F9;
    border-right: 1px solid #E2E8F0;
}

.stTextArea textarea {
    background-color: #FFFFFF !important;
    color: #1F2937 !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 10px !important;
}

.stTextArea textarea::placeholder {
    color: #64748B !important;
    opacity: 1;
}

.stButton > button {
    background-color: #1D4ED8 !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    padding: 10px 20px !important;
    transition: 0.2s ease;
}

.stButton > button p {
    color: white !important;
}

.stButton > button:hover {
    background-color: #1E40AF !important;
}

.stDownloadButton > button {
    background-color: #1D4ED8 !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}

.stDownloadButton > button p {
    color: white !important;
}

.stDownloadButton > button:hover {
    background-color: #1E40AF !important;
}

[data-testid="stMetric"] {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 18px;
}

[data-testid="stExpander"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
}

hr {
    border-color: #E2E8F0;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 4. LOAD SAVED ML MODELS
# ==========================================

MODEL_PATH = (
    Path(__file__).parent
    / "models"
    / "offershield_models.pkl"
)

artifacts = joblib.load(MODEL_PATH)

lr_model = artifacts["logistic_regression"]

rf_model = artifacts["random_forest"]

tfidf = artifacts["tfidf_vectorizer"]

lr_threshold = artifacts["logistic_regression_threshold"]

rf_threshold = artifacts["random_forest_threshold"]


# ==========================================
# 5. PDF HISTORY GENERATOR
# ==========================================

def create_history_pdf(history):

    pdf_buffer = io.BytesIO()

    pdf = canvas.Canvas(
        pdf_buffer,
        pagesize=A4
    )

    pdf.setTitle("OfferShield AI Analysis Report")

    width, height = A4

    y = height - 50

    pdf.setFont("Helvetica-Bold", 18)

    pdf.drawString(
        50,
        y,
        "OfferShield AI - Analysis History"
    )

    y -= 40

    for index, item in enumerate(history, start=1):

        if y < 120:

            pdf.showPage()

            y = height - 50

        pdf.setFont("Helvetica-Bold", 12)

        pdf.drawString(
            50,
            y,
            f"Analysis {index}"
        )

        y -= 22

        pdf.setFont("Helvetica", 10)

        fraud_score = float(
            str(item["Fraud Score"]).replace("%", "").strip()
        )

        details = [
            f'Date & Time: {item["Date & Time"]}',
            f'Fraud Score: {fraud_score:.2f}%',
            f'Risk Level: {item["Risk Level"]}',
            f'Suspicious Indicators: {item["Suspicious Indicators"]}'
        ]

        for detail in details:

            if y < 70:

                pdf.showPage()

                y = height - 50

                pdf.setFont("Helvetica", 10)

            pdf.drawString(50, y, detail)

            y -= 16

        y -= 8

        pdf.setFont("Helvetica-Bold", 10)

        pdf.drawString(
            50,
            y,
            "Job Description:"
        )

        y -= 16

        pdf.setFont("Helvetica", 9)

        description_lines = simpleSplit(
            item["Job Description"],
            "Helvetica",
            9,
            width - 100
        )

        for line in description_lines:

            if y < 70:

                pdf.showPage()

                y = height - 50

                pdf.setFont("Helvetica", 9)

            pdf.drawString(50, y, line)

            y -= 13

        y -= 8

        pdf.setFont("Helvetica-Bold", 10)

        pdf.drawString(
            50,
            y,
            "Detected Indicators:"
        )

        y -= 16

        pdf.setFont("Helvetica", 9)

        indicators = item.get(
            "Detected Indicators",
            []
        )

        explanations = item.get(
            "Indicator Explanations",
            {}
        )

        if indicators:

            for indicator in indicators:

                if y < 70:

                    pdf.showPage()

                    y = height - 50

                    pdf.setFont("Helvetica", 9)

                pdf.drawString(
                    55,
                    y,
                    f"- {indicator}"
                )

                y -= 13

                explanation = explanations.get(
                    indicator,
                    ""
                )

                explanation_lines = simpleSplit(
                    explanation,
                    "Helvetica",
                    9,
                    width - 110
                )

                for line in explanation_lines:

                    if y < 70:

                        pdf.showPage()

                        y = height - 50

                        pdf.setFont("Helvetica", 9)

                    pdf.drawString(
                        65,
                        y,
                        line
                    )

                    y -= 12

        else:

            pdf.drawString(
                55,
                y,
                "No suspicious indicators detected."
            )

            y -= 15

        y -= 25

    if y < 80:

        pdf.showPage()

        y = height - 50

    pdf.setFont("Helvetica-Bold", 10)

    pdf.drawString(
        50,
        y,
        "Disclaimer:"
    )

    y -= 16

    pdf.setFont("Helvetica", 9)

    disclaimer_lines = simpleSplit(
        "OfferShield AI provides an ML-based risk assessment. "
        "This result is not proof that a job posting is genuine "
        "or fraudulent. Always verify the employer independently.",
        "Helvetica",
        9,
        width - 100
    )

    for line in disclaimer_lines:

        pdf.drawString(50, y, line)

        y -= 13

    pdf.save()

    pdf_buffer.seek(0)

    return pdf_buffer.getvalue()


# ==========================================
# 6. DASHBOARD
# ==========================================

if page == "Dashboard":

    st.title("🛡️ OfferShield AI")

    st.markdown(
        "### AI-Powered Job Fraud Detection & Risk Assessment"
    )

    st.caption(
        "An intelligent system to identify potentially suspicious job postings."
    )

    st.write(
        "Identify potentially fraudulent job postings using Machine Learning."
    )

    st.success("✅ OfferShield AI is running successfully!")

    st.subheader("🛡️ About OfferShield AI")

    st.write("""
    OfferShield AI is an AI-powered job fraud detection system
    designed to help job seekers identify potentially suspicious
    job postings.

    The application uses Machine Learning and Natural Language
    Processing techniques to analyze job descriptions and
    identify patterns associated with fraudulent recruitment.
    """)

    st.divider()

    # Dashboard Statistics

    st.subheader("📊 Dashboard Overview")

    total_analyses = len(
        st.session_state.analysis_history
    )

    high_risk = sum(
        1 for item in st.session_state.analysis_history
        if item["Risk Level"] == "High"
    )

    medium_risk = sum(
        1 for item in st.session_state.analysis_history
        if item["Risk Level"] == "Medium"
    )

    low_risk = sum(
        1 for item in st.session_state.analysis_history
        if item["Risk Level"] == "Low"
    )

    total_indicators = sum(
        item["Suspicious Indicators"]
        for item in st.session_state.analysis_history
    )

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Total Analyses", total_analyses)

    col2.metric("High Risk", high_risk)

    col3.metric("Medium Risk", medium_risk)

    col4.metric("Low Risk", low_risk)

    col5.metric("Suspicious Indicators", total_indicators)

    st.divider()

    # Risk Distribution Donut Chart

    st.subheader("📊 Risk Distribution")

    if total_analyses > 0:

        risk_data = pd.DataFrame({
            "Risk Level": ["High", "Medium", "Low"],
            "Count": [high_risk, medium_risk, low_risk]
        })

        risk_data = risk_data[
            risk_data["Count"] > 0
        ]

        fig = px.pie(
            risk_data,
            names="Risk Level",
            values="Count",
            hole=0.6,
            color="Risk Level",
            color_discrete_map={
                "High": "#EF4444",
                "Medium": "#F59E0B",
                "Low": "#22C55E"
            }
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent+label"
        )

        fig.update_layout(
            showlegend=True,
            annotations=[
                dict(
                    text=str(total_analyses),
                    x=0.5,
                    y=0.5,
                    font_size=25,
                    showarrow=False
                )
            ],
            margin=dict(
                t=20,
                b=20,
                l=20,
                r=20
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info(
            "No analysis data available yet. "
            "Analyze a job posting to view risk distribution."
        )

    st.divider()

    # Recent Analysis Summary

    st.subheader("🕒 Recent Analysis Summary")

    if st.session_state.analysis_history:

        recent_analyses = (
            st.session_state.analysis_history[-3:][::-1]
        )

        for item in recent_analyses:

            col1, col2, col3 = st.columns(3)

            col1.caption("Date & Time")

            col1.write(item["Date & Time"])

            col2.caption("Fraud Score")

            col2.write(
                f'{float(str(item["Fraud Score"]).replace("%", "").strip()):.2f}%'
            )

            col3.caption("Risk Level")

            if item["Risk Level"] == "High":

                col3.error("High Risk")

            elif item["Risk Level"] == "Medium":

                col3.warning("Medium Risk")

            else:

                col3.success("Low Risk")

            st.divider()

    else:

        st.info("No recent analyses available.")

    # Key Features

    st.subheader("✨ Key Features")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown("### 🤖 AI Detection")

        st.write(
            "Machine Learning-based job fraud risk assessment."
        )

    with col2:

        st.markdown("### 📊 Risk Analysis")

        st.write(
            "Identify suspicious patterns and risk levels."
        )

    with col3:

        st.markdown("### 📄 PDF Reports")

        st.write(
            "Generate and download analysis history reports."
        )

    st.divider()

    # Quick Access

    st.subheader("🚀 Quick Access")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.button(
            "🔍 Analyze a Job",
            use_container_width=True,
            on_click=go_to_page,
            args=("Analyze Job",)
        )

    with col2:

        st.button(
            "📜 View Analysis History",
            use_container_width=True,
            on_click=go_to_page,
            args=("Analysis History",)
        )

    with col3:

        if st.session_state.analysis_history:

            pdf_data = create_history_pdf(
                st.session_state.analysis_history
            )

            st.download_button(
                label="📄 Download History as PDF",
                data=pdf_data,
                file_name="OfferShield_AI_Analysis_History.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        else:

            st.button(
                "📄 Download History as PDF",
                use_container_width=True,
                disabled=True
            )


# ==========================================
# 7. ABOUT PAGE
# ==========================================

elif page == "About":

    st.title("ℹ️ About OfferShield AI")

    st.write("""
    OfferShield AI is an AI-powered job fraud detection
    application developed to help job seekers assess
    suspicious job postings.

    It uses Natural Language Processing and Machine
    Learning to analyze job descriptions and identify
    patterns commonly associated with fraudulent jobs.
    """)

    st.subheader("🎯 Project Objective")

    st.write(
        "To help job seekers make more informed decisions "
        "before applying for job opportunities."
    )

    st.subheader("⚙️ Technologies Used")

    st.write("""
    - Python
    - Streamlit
    - Machine Learning
    - Natural Language Processing
    - TF-IDF
    - Random Forest
    - Logistic Regression
    """)

    st.info(
        "Disclaimer: OfferShield AI provides an ML-based risk "
        "assessment. Its results are not proof that a job is "
        "genuine or fraudulent."
    )

# ==========================================
# 8. ANALYZE JOB
# ==========================================

elif page == "Analyze Job":

    st.title("🔍 Analyze Job Posting")

    st.write(
        "Paste a job description below to analyze its fraud risk."
    )

    job_description = st.text_area(
        "Enter Job Description",
        height=250,
        placeholder="Paste the complete job description here..."
    )

    if st.button("🔍 Analyze Job", use_container_width=True):

        if not job_description.strip():

            st.warning("Please enter a job description.")

        else:

            with st.spinner("Analyzing job description..."):

                # Text Cleaning

                cleaned_text = re.sub(
                    r"\s+",
                    " ",
                    job_description.lower()
                ).strip()

                # Machine Learning Prediction

                text_vector = tfidf.transform(
                    [cleaned_text]
                )

                fraud_probability = rf_model.predict_proba(
                    text_vector
                )[0][1]

                fraud_percentage = fraud_probability * 100

                prediction = (
                    1 if fraud_probability >= rf_threshold else 0
                )

                # Risk Classification

                if fraud_probability >= 0.4:

                    risk_level = "High"

                elif fraud_probability >= 0.2:

                    risk_level = "Medium"

                else:

                    risk_level = "Low"

                # Suspicious Keywords

                suspicious_keywords = {

                    "Registration Fee": [
                        "registration fee",
                        "pay registration",
                        "processing fee",
                        "security deposit",
                        "payment required"
                    ],

                    "Unrealistic Salary": [
                        "earn $5000",
                        "earn 5000",
                        "high salary",
                        "easy money",
                        "guaranteed income",
                        "earn money daily"
                    ],

                    "No Interview Required": [
                        "no interview",
                        "without interview",
                        "immediate selection",
                        "direct selection",
                        "selection guaranteed"
                    ],

                    "Suspicious Communication": [
                        "whatsapp",
                        "telegram",
                        "contact on whatsapp",
                        "message us on telegram"
                    ],

                    "Unrealistic Promises": [
                        "no experience required",
                        "work only 1 hour",
                        "earn from home easily",
                        "guaranteed job"
                    ]
                }

                indicator_explanations = {

                    "Registration Fee":
                        "The employer is asking for money before providing a job opportunity.",

                    "Unrealistic Salary":
                        "The job promises unusually high earnings that may be unrealistic.",

                    "No Interview Required":
                        "The employer promises selection without a proper interview process.",

                    "Suspicious Communication":
                        "The job uses informal communication platforms such as WhatsApp or Telegram.",

                    "Unrealistic Promises":
                        "The job makes unrealistic promises about salary, experience, or working hours."
                }

                found_indicators = []

                for category, keywords in suspicious_keywords.items():

                    for keyword in keywords:

                        if keyword in cleaned_text:

                            if category not in found_indicators:

                                found_indicators.append(category)

                            break

                # Analysis Time

                analysis_time = datetime.now().strftime(
                    "%d-%m-%Y %I:%M:%S %p"
                )

                # Save Analysis to MySQL

                analysis_record = {

                    "Date & Time": analysis_time,

                    "Fraud Score": round(
                        fraud_percentage,
                        2
                    ),

                    "Risk Level": risk_level,

                    "Suspicious Indicators": len(
                        found_indicators
                    ),

                    "Job Description": job_description,

                    "Detected Indicators": found_indicators,

                    "Indicator Explanations": indicator_explanations
                }

                connection = get_db_connection()

                if connection:

                    try:

                        cursor = connection.cursor()

                        insert_query = """
                        INSERT INTO analysis_history
                        (
                            user_id,
                            fraud_score,
                            risk_level,
                            suspicious_indicators,
                            job_description,
                            detected_indicators,
                            indicator_explanations
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                        """

                        cursor.execute(
                            insert_query,
                            (
                                st.session_state.current_user["user_id"],
                                round(fraud_percentage, 2),
                                risk_level,
                                len(found_indicators),
                                job_description,
                                json.dumps(found_indicators),
                                json.dumps(indicator_explanations)
                            )
                        )

                        connection.commit()

                        st.session_state.analysis_history = load_user_history(
                            st.session_state.current_user["user_id"]
                        )

                        cursor.close()

                    except Exception as error:

                        st.error(
                            f"Could not save analysis: {error}"
                        )

                    finally:

                        connection.close()

                # Display Analysis Results

                st.divider()

                st.subheader("📊 Analysis Results")

                st.progress(
                    int(fraud_percentage)
                )

                st.caption(
                    f"Model Fraud Score: {fraud_percentage:.2f}%"
                )

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Fraud Score",
                    f"{fraud_percentage:.2f}%"
                )

                col2.metric(
                    "Risk Level",
                    risk_level
                )

                col3.metric(
                    "Suspicious Indicators",
                    len(found_indicators)
                )

                # Risk Explanation

                st.subheader("🚨 Risk Assessment")

                if prediction == 1:

                    st.error(
                        "Potentially Fraudulent Job Posting"
                    )

                elif (
                    len(found_indicators) >= 3
                    or (
                        risk_level == "Medium"
                        and len(found_indicators) >= 1
                    )
                ):

                    st.warning(
                        "Caution: This job posting contains suspicious patterns."
                    )

                else:

                    st.success(
                        "Lower Risk: No major suspicious patterns detected."
                    )

                # Suspicious Indicators

                st.subheader("🔎 Suspicious Indicators Detected")

                if found_indicators:

                    for indicator in found_indicators:

                        st.warning(
                            f"⚠️ {indicator}"
                        )

                        st.write(
                            indicator_explanations[indicator]
                        )

                else:

                    st.success(
                        "No suspicious keyword indicators detected."
                    )

                st.divider()

                st.info(
                    "Disclaimer: This is an AI-based risk assessment. "
                    "Always verify the employer independently before "
                    "sharing personal information or making payments."
                )

                # Generate Analysis Report

                report_text = f"""
OFFERSHIELD AI - JOB FRAUD ANALYSIS REPORT

Date & Time: {analysis_time}

Fraud Score: {fraud_percentage:.2f}%

Risk Level: {risk_level}

Suspicious Indicators: {len(found_indicators)}

JOB DESCRIPTION:

{job_description}

DETECTED INDICATORS:
"""

                if found_indicators:

                    for indicator in found_indicators:

                        report_text += (
                            f"\n- {indicator}: "
                            f"{indicator_explanations[indicator]}\n"
                        )

                else:

                    report_text += "\nNo suspicious keyword indicators detected."

                report_text += """

DISCLAIMER:
This report provides an AI-based risk assessment.
It does not guarantee that a job is genuine or fraudulent.
"""

                st.download_button(
                    label="📄 Download Analysis Report",
                    data=report_text,
                    file_name="OfferShield_AI_Analysis_Report.txt",
                    mime="text/plain",
                    use_container_width=True
                )


# ==========================================
# 9. ANALYSIS HISTORY
# ==========================================

elif page == "Analysis History":

    st.divider()

    st.header("📜 Analysis History")

    if st.session_state.analysis_history:

        # Download History PDF

        pdf_buffer = create_history_pdf(
            st.session_state.analysis_history
        )

        st.download_button(
            label="📄 Download Complete History PDF",
            data=pdf_buffer,
            file_name="OfferShield_AI_Analysis_History.pdf",
            mime="application/pdf"
        )

        st.divider()

        # Display Saved Analyses

        for index, item in enumerate(
            st.session_state.analysis_history[::-1]
        ):

            with st.expander(
                f"Analysis {index + 1} - {item['Date & Time']}"
            ):

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Fraud Score",
                    f"{float(str(item['Fraud Score']).replace('%', '').strip()):.2f}%"
                )

                col2.metric(
                    "Risk Level",
                    item["Risk Level"]
                )

                col3.metric(
                    "Suspicious Indicators",
                    item["Suspicious Indicators"]
                )

                st.subheader("Job Description")

                st.write(
                    item["Job Description"]
                )

                st.subheader("Detected Indicators")

                if item["Detected Indicators"]:

                    for indicator in item["Detected Indicators"]:

                        st.warning(
                            f"⚠️ {indicator}"
                        )

                        explanation = item[
                            "Indicator Explanations"
                        ].get(indicator, "")

                        st.write(explanation)

                else:

                    st.success(
                        "No suspicious keyword indicators detected."
                    )

        st.divider()

        # Clear Analysis History

        if st.button(
            "🗑️ Clear Analysis History",
            use_container_width=True
        ):

            connection = get_db_connection()

            if connection:

                try:

                    cursor = connection.cursor()

                    cursor.execute(
                        """
                        DELETE FROM analysis_history
                        WHERE user_id = %s
                        """,
                        (
                            st.session_state.current_user["user_id"],
                        )
                    )

                    connection.commit()

                    st.session_state.analysis_history = []

                    cursor.close()

                    st.success(
                        "Your analysis history has been cleared successfully."
                    )

                    st.rerun()

                except Exception as error:

                    st.error(
                        f"Could not clear history: {error}"
                    )

                finally:

                    connection.close()

    else:

        st.info(
            "No analysis history available. "
            "Analyze a job posting to see your saved history here."
        )
