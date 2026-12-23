import json
import io
import re
import smtplib
import ssl
import time

import joblib
import bcrypt
import mysql.connector
import streamlit as st
import pandas as pd
import plotly.express as px

from email.message import EmailMessage
from html import escape
from pathlib import Path
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.graphics.shapes import Drawing, String, Rect, Circle
from reportlab.graphics.charts.piecharts import Pie


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="OfferShield AI",
    page_icon="🛡️",
    layout="wide"
)


# ==========================================
# 2. GLOBAL THEME AND CUSTOM STYLING
# ==========================================

st.markdown("""
<style>

:root {
    --os-charcoal: #202A25;
    --os-emerald: #087F5B;
    --os-background: #F1F5F2;
    --os-muted: #52665A;
    --os-border: #D5E3DA;
}

.developer-credit {
    position: fixed;
    bottom: 12px;
    right: 20px;
    font-size: 20px;
    font-weight: 700;
    color: #087F5B;
    background-color: #F1F5F2;
    padding: 6px 12px;
    border-radius: 8px;
    z-index: 999;
    pointer-events: none;
}

.stApp {
    background-color: #F1F5F2;
    color: #202A25;
}

[data-testid="stHeader"] {
    background-color: #F1F5F2;
}

.block-container {
    padding-top: 3.25rem;
    padding-bottom: 3rem;
    max-width: 1440px;
}

.stApp h1 {
    color: #202A25 !important;
    font-size: clamp(32px, 4vw, 44px) !important;
    font-weight: 800 !important;
    line-height: 1.2 !important;
}

.stApp h2 {
    color: #087F5B !important;
    font-size: 30px !important;
    font-weight: 750 !important;
    line-height: 1.25 !important;
}

.stApp h3 {
    color: #087F5B !important;
    font-size: 24px !important;
    font-weight: 700 !important;
    line-height: 1.3 !important;
}

[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stWidgetLabel"] p,
[data-testid="stRadio"] label p {
    font-size: 18px !important;
    line-height: 1.55 !important;
}

[data-testid="stWidgetLabel"] p {
    font-weight: 600 !important;
}

[data-testid="stCaptionContainer"] p {
    font-size: 16px !important;
    color: #52665A !important;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background-color: #202A25 !important;
    border-right: 1px solid #34453C;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #77D5A5 !important;
    font-size: 26px !important;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #F1F5F2 !important;
    font-size: 18px !important;
}

[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 10px;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 7px 2px;
}

[data-testid="stSidebar"] button {
    color: #F1F5F2;
}

/* INPUT FIELDS */

.stTextArea textarea,
.stTextInput input {
    background-color: #FFFFFF !important;
    color: #202A25 !important;
    font-size: 18px !important;
    line-height: 1.5 !important;
}

.stTextInput input {
    min-height: 48px;
}

.stTextArea textarea::placeholder,
.stTextInput input::placeholder {
    color: #64748B !important;
    opacity: 1;
}

.stTextArea [data-baseweb="textarea"],
.stTextInput [data-baseweb="input"] {
    border: 1px solid #A7C4B2 !important;
    border-radius: 10px !important;
    background: #FFFFFF !important;
}

.stTextArea [data-baseweb="textarea"]:focus-within,
.stTextInput [data-baseweb="input"]:focus-within {
    border-color: #087F5B !important;
    box-shadow: 0 0 0 2px rgba(8,127,91,0.18);
}

/* BUTTONS */

.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] button {
    background-color: #087F5B !important;
    color: #FFFFFF !important;
    border: 1px solid #087F5B !important;
    border-radius: 10px !important;
    padding: 12px 20px !important;
    min-height: 50px !important;
    font-weight: 700 !important;
    transition: background 0.2s ease,
                box-shadow 0.2s ease;
}

.stButton > button p,
.stDownloadButton > button p,
[data-testid="stFormSubmitButton"] button p {
    color: #FFFFFF !important;
    font-size: 18px !important;
    font-weight: 700 !important;
    line-height: 1.35 !important;
}

.stButton > button:hover:not(:disabled),
.stDownloadButton > button:hover:not(:disabled),
[data-testid="stFormSubmitButton"] button:hover:not(:disabled) {
    background-color: #065F46 !important;
    box-shadow: 0 4px 12px rgba(8,127,91,0.22);
}

.stButton > button:focus-visible,
.stDownloadButton > button:focus-visible,
[data-testid="stFormSubmitButton"] button:focus-visible {
    outline: 3px solid #52B788 !important;
    outline-offset: 2px;
}

.stButton > button:disabled,
.stDownloadButton > button:disabled,
[data-testid="stFormSubmitButton"] button:disabled {
    opacity: 0.48 !important;
    cursor: not-allowed;
}

/* KPI CARDS */

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #D5E3DA;
    border-top: 4px solid #087F5B;
    border-radius: 14px;
    padding: 18px;
}

[data-testid="stMetricLabel"] p {
    font-size: 17px !important;
    font-weight: 650 !important;
    white-space: normal !important;
}

[data-testid="stMetricValue"],
[data-testid="stMetricValue"] > div {
    font-size: 34px !important;
    font-weight: 800 !important;
    color: #087F5B !important;
}

.os-metrics {
    display: grid;
    grid-template-columns:
        repeat(auto-fit, minmax(min(170px,100%),1fr));
    gap: 14px;
    margin: 8px 0 16px;
}

.os-kpi {
    background-color: #FFFFFF;
    border: 1px solid #D5E3DA;
    border-top: 4px solid var(--accent);
    border-radius: 14px;
    padding: 18px;
    min-width: 0;
    box-shadow: 0 4px 14px rgba(32,42,37,0.06);
}

.os-kpi-label {
    color: #52665A;
    font-size: 17px;
    font-weight: 650;
    line-height: 1.35;
    overflow-wrap: anywhere;
}

.os-kpi-value {
    color: var(--accent);
    font-size: clamp(28px, 3vw, 36px);
    font-weight: 800;
    line-height: 1.25;
    margin-top: 10px;
    overflow-wrap: anywhere;
}

/* ANALYSIS HISTORY */

[data-testid="stExpander"] {
    background-color: #FFFFFF;
    border: 1px solid #D5E3DA;
    border-radius: 12px;
}

[data-testid="stExpander"] summary p {
    font-size: 18px !important;
    font-weight: 650 !important;
}

/* AUTHENTICATION FORMS */

[data-testid="stForm"] {
    background-color: #FFFFFF;
    border: 1px solid #D5E3DA;
    border-radius: 16px;
    padding: 24px;
    box-shadow: 0 8px 25px rgba(32,42,37,0.07);
}

[data-baseweb="tab-list"] {
    gap: 8px;
}

[data-baseweb="tab"] {
    min-height: 48px;
    flex: 1;
}

[data-baseweb="tab"] p {
    font-size: 20px !important;
    font-weight: 700 !important;
}

[data-baseweb="tab"][aria-selected="true"] {
    color: #087F5B !important;
}

[data-baseweb="tab-highlight"] {
    background-color: #087F5B !important;
}

[data-testid="stSegmentedControl"] button {
    min-height: 46px;
}

[data-testid="stSegmentedControl"] button p {
    font-size: 18px !important;
    font-weight: 700 !important;
}

[data-testid="stAlert"] p {
    font-size: 18px !important;
}

hr {
    border-color: #C8D9CE !important;
}

/* MOBILE RESPONSIVE */

@media (max-width: 640px) {

    .block-container {
        padding: 2.75rem 1rem 2rem !important;
    }

    .stApp h2 {
        font-size: 25px !important;
    }

    .stApp h3 {
        font-size: 21px !important;
    }

    [data-testid="stForm"] {
        padding: 16px;
    }

    .os-metrics {
        gap: 10px;
    }

    .os-kpi {
        padding: 14px;
    }

    .developer-credit {
        font-size: 14px;
        right: 8px;
    }

}

</style>
<div class="developer-credit">Presented by Sakshi Gupta</div>
""", unsafe_allow_html=True)


# ==========================================
# 3. RISK COLORS AND CUSTOM KPI CARDS
# ==========================================

RISK_COLORS = {
    "High": "#B91C1C",
    "Medium": "#92400E",
    "Low": "#087F5B"
}


def show_metrics(items):

    cards = []

    for label, value, accent in items:

        cards.append(
            f'<div class="os-kpi" style="--accent:{accent}">'
            f'<div class="os-kpi-label">{escape(str(label))}</div>'
            f'<div class="os-kpi-value">{escape(str(value))}</div>'
            '</div>'
        )

    st.markdown(
        '<div class="os-metrics">'
        + "".join(cards)
        + '</div>',
        unsafe_allow_html=True
    )


def show_analysis_metrics(score, risk, indicators):

    show_metrics([

        (
            "Fraud Score",
            f"{float(score):.2f}%",
            RISK_COLORS.get(risk, "#087F5B")
        ),

        (
            "Risk Level",
            risk,
            RISK_COLORS.get(risk, "#087F5B")
        ),

        (
            "Suspicious Indicators",
            indicators,
            "#087F5B"
        )

    ])


# ==========================================
# 4. MYSQL DATABASE CONNECTION
# ==========================================

def get_db_connection():

    try:

        return mysql.connector.connect(
            **st.secrets["mysql"]
        )

    except Exception as error:

        st.error(
            f"Database connection failed: {error}"
        )

        return None


# ==========================================
# 5. USER AUTHENTICATION FUNCTIONS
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
        return "database_error", None

    cursor = connection.cursor(dictionary=True)

    try:

        query = """
            SELECT user_id, name, email, password_hash
            FROM users
            WHERE email = %s
        """

        cursor.execute(
            query,
            (email,)
        )

        user = cursor.fetchone()

        if user is None:

            return "not_registered", None

        if bcrypt.checkpw(

            password.encode("utf-8"),

            user["password_hash"].encode("utf-8")

        ):

            return "success", {

                "user_id": user["user_id"],

                "name": user["name"],

                "email": user["email"]

            }

        return "invalid_password", None

    except Exception:

        return "database_error", None

    finally:

        cursor.close()
        connection.close()


def valid_email(email):

    return bool(
        re.fullmatch(
            r"[^\s@<>;,]+@[^\s@<>;,]+\.[^\s@<>;,]+",
            email
        )
    )


# ==========================================
# 6. JOB CREDIBILITY ASSESSMENT
# ==========================================

CREDIBILITY_KEY = "__credibility_v1"

CREDIBILITY_NOTE = (
    "These are text-based credibility checks, separate "
    "from the Machine Learning prediction. Missing "
    "information does not prove fraud. OfferShield AI "
    "does not independently verify companies or websites."
)


def assess_job_credibility(description):

    text = str(description or "")

    lower = re.sub(
        r"\s+",
        " ",
        text
    ).strip().lower()

    reasons = []

    # CHECK COMPANY IDENTITY

    company_label = re.search(

        r"(?im)^\s*(?:company(?:\s+name)?|employer|organisation|organization)\s*[:\-]\s*([^\n\r]{2,120})",

        text

    )

    company_value = (

        company_label.group(1).strip().lower()

        if company_label

        else ""

    )

    named_company = bool(

        company_value

        and not re.fullmatch(

            r"(?:n/?a|none|unknown|confidential|not disclosed|not mentioned|undisclosed|a company|our company|company|tbd|\-+)[.! ]*",

            company_value

        )

    )

    named_company = named_company or bool(

        re.search(

            r"\b[A-Z][\w&.'-]*(?:\s+[A-Z][\w&.'-]*){0,4}\s+(?:Pvt\.?\s*Ltd\.?|Private Limited|Limited|Ltd\.?|LLP|LLC|Inc\.?|Corporation)\b",

            text

        )

    )

    named_company = named_company or bool(

        re.search(

            r"\b(?:join|at|with)\s+[A-Z][A-Za-z0-9&.'-]+(?:\s+[A-Z][A-Za-z0-9&.'-]+){0,3}(?=\s+(?:as|is hiring|we are hiring|seeks|has an opening)\b|[,.!\n])",

            text

        )

    )

    if not named_company:

        reasons.append(
            "The employer name is not clearly identifiable. "
            "Confirm the company's full name and official "
            "careers page."
        )

    # CHECK EMAIL AND WEBSITE

    email_domains = re.findall(

        r"\b[\w.+-]+@([a-z0-9.-]+\.[a-z]{2,})\b",

        lower

    )

    free_domains = {

        "gmail.com",
        "yahoo.com",
        "yahoo.co.in",
        "hotmail.com",
        "outlook.com",
        "live.com",
        "icloud.com",
        "proton.me",
        "protonmail.com",
        "rediffmail.com",
        "aol.com"

    }

    work_domain = any(

        domain not in free_domains

        for domain in email_domains

    )

    urls = re.findall(

        r"(?:https?://|www\.)[^\s<>]+",

        lower

    )

    website = False

    excluded_domains = (

        "linkedin.com",
        "facebook.com",
        "instagram.com",
        "whatsapp.com",
        "wa.me",
        "t.me",
        "telegram.org",
        "bit.ly",
        "tinyurl.com",
        "forms.gle"

    )

    for url in urls:

        host = re.sub(

            r"^(?:https?://|www\.)",

            "",

            url

        ).split("/")[0]

        host = host.split("?")[0].rstrip(".,;:)")

        if "." in host and not any(

            host == domain

            or host.endswith("." + domain)

            for domain in excluded_domains

        ):

            website = True

            break

    website = website or bool(

        re.search(

            r"(?im)^\s*(?:company website|official website|website)\s*:\s*[a-z0-9-]+(?:\.[a-z0-9-]+)+\b",

            text

        )

    )

    if not (work_domain or website):

        reasons.append(
            "No company website or work-domain email "
            "was recognized in the job description. "
            "Verify the company's official contact details."
        )

    if email_domains and not work_domain:

        reasons.append(
            "Only personal or free email addresses "
            "were recognized. Confirm that the recruiter "
            "is authorized by the company."
        )

    # CHECK RESPONSIBILITIES

    duties = re.search(

        r"\b(?:responsibilit(?:y|ies)|duties|day.to.day|"
        r"you will|your role|analy[sz]e|develop|prepare|"
        r"maintain|manage|support|design|process|review|"
        r"create|monitor|assist|handle|coordinate|write|"
        r"build|perform|conduct|collect|report|reconcile|"
        r"teach|deliver|operate|test|resolve|respond)\b",

        lower

    )

    if not duties:

        reasons.append(
            "Specific job responsibilities are not clearly "
            "described. Ask for the expected tasks and "
            "a detailed role description."
        )

    # CHECK RECRUITMENT PROCESS

    process = re.search(

        r"\b(?:interview|assessment|screening|"
        r"recruitment process|selection process|hiring process|"
        r"apply|application|submit (?:your )?(?:resume|cv))\b",

        lower

    )

    if not process:

        reasons.append(
            "The application or selection process is not "
            "clearly described. Confirm how candidates "
            "are screened and hired."
        )

    return reasons


def credibility_for_record(item):

    if isinstance(
        item.get("Credibility Reasons"),
        list
    ):

        return (

            item["Credibility Reasons"],

            bool(
                item.get(
                    "Credibility Reconstructed",
                    False
                )
            )

        )

    return (

        assess_job_credibility(
            item.get("Job Description", "")
        ),

        True

    )


# ==========================================
# 7. DISPLAY SUSPICIOUS INDICATORS
# ==========================================

def show_indicators(item):

    st.subheader(
        "🔎 Detected Suspicious Indicators"
    )

    indicators = (
        item.get("Detected Indicators") or []
    )

    explanations = (
        item.get("Indicator Explanations") or {}
    )

    if indicators:

        for indicator in indicators:

            st.warning(
                f"⚠️ {indicator}"
            )

            if explanations.get(indicator):

                st.write(
                    explanations[indicator]
                )

    else:

        st.info(
            "No predefined suspicious keyword "
            "indicators were detected."
        )


# ==========================================
# 8. DISPLAY CREDIBILITY REASONS
# ==========================================

def show_credibility(item):

    st.subheader(
        "⚠️ Why is this job suspicious?"
    )

    reasons, reconstructed = credibility_for_record(item)

    if reconstructed:

        st.caption(
            "Credibility checks recalculated from "
            "this older saved job description."
        )

    if reasons:

        for reason in reasons:

            st.warning(reason)

    else:

        st.info(
            "No additional missing-detail concerns "
            "were detected. Employer authenticity "
            "still needs to be verified."
        )

    st.caption(CREDIBILITY_NOTE)

    if (

        item.get("Risk Level") == "High"

        and not item.get("Detected Indicators")

    ):

        st.info(
            "The Machine Learning model flagged this posting "
            "despite zero predefined keyword matches. "
            "The credibility concerns above are separate "
            "verification checks, not the model's exact "
            "prediction reasons."
        )


# ==========================================
# 9. LOAD USER-SPECIFIC HISTORY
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

        cursor.execute(
            query,
            (user_id,)
        )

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

            explanations = json.loads(
                row["indicator_explanations"] or "{}"
            )

            if not isinstance(explanations, dict):

                explanations = {}

            saved_credibility = explanations.pop(
                CREDIBILITY_KEY,
                None
            )

            if (

                isinstance(saved_credibility, dict)

                and isinstance(
                    saved_credibility.get("reasons"),
                    list
                )

            ):

                credibility_reasons = (
                    saved_credibility["reasons"]
                )

                reconstructed = False

            else:

                credibility_reasons = assess_job_credibility(
                    row["job_description"]
                )

                reconstructed = True

            history.append({

                "Date & Time": date_time,

                "Fraud Score": float(
                    row["fraud_score"]
                ),

                "Risk Level":
                    row["risk_level"],

                "Suspicious Indicators":
                    row["suspicious_indicators"],

                "Job Description":
                    row["job_description"],

                "Detected Indicators": json.loads(
                    row["detected_indicators"] or "[]"
                ),

                "Indicator Explanations":
                    explanations,

                "Credibility Reasons":
                    credibility_reasons,

                "Credibility Reconstructed":
                    reconstructed

            })

        return history

    except Exception as error:

        st.error(
            f"History loading failed: {error}"
        )

        return []

    finally:

        cursor.close()
        connection.close()


# ==========================================
# 10. SESSION STATE
# ==========================================

if "current_user" not in st.session_state:

    st.session_state.current_user = None

if "analysis_history" not in st.session_state:

    st.session_state.analysis_history = []


# ==========================================
# 11. LOGIN AND SIGNUP SCREEN
# AUTOMATIC REDIRECTION
# ==========================================

if st.session_state.current_user is None:

    st.markdown("""
<style>

.block-container {
    max-width: 640px !important;
    margin: 0 auto;
}

.os-auth-heading {
    text-align: center;
    margin-bottom: 24px;
}

.os-auth-heading h1 {
    margin-bottom: 8px;
}

.os-auth-heading p {
    color: #52665A;
    font-size: 18px;
    line-height: 1.5;
}

</style>
<div class="os-auth-heading"><h1>🛡️ OfferShield AI</h1><p>AI-powered job fraud detection.<br>Sign in or create an account to get started.</p></div>
""", unsafe_allow_html=True)

    redirect = st.session_state.pop(
        "_auth_redirect",
        None
    )

    if redirect:

        st.session_state.auth_mode = redirect

    if st.session_state.get("auth_mode") not in (

        "Login",

        "Sign Up"

    ):

        st.session_state.auth_mode = "Login"

    prefill = st.session_state.pop(
        "_auth_prefill",
        None
    )

    if prefill:

        st.session_state[prefill[0]] = prefill[1]

    auth_mode = st.segmented_control(

        "Account",

        ["Login", "Sign Up"],

        key="auth_mode",

        required=True,

        width="stretch",

        label_visibility="collapsed"

    )

    flash = st.session_state.pop(
        "_auth_flash",
        None
    )

    # LOGIN SCREEN

    if auth_mode == "Login":

        st.subheader(
            "Login to Your Account"
        )

        if flash:

            st.success(flash)

        with st.form("login_form"):

            login_email = st.text_input(

                "Email Address",

                key="auth_login_email"

            )

            login_password = st.text_input(

                "Password",

                type="password"

            )

            login_button = st.form_submit_button(

                "Login",

                use_container_width=True

            )

            if login_button:

                if not login_email.strip() or not login_password:

                    st.warning(
                        "Please enter email and password."
                    )

                elif not valid_email(
                    login_email.strip()
                ):

                    st.warning(
                        "Please enter a valid email address."
                    )

                elif len(login_password.encode("utf-8")) > 72:

                    st.error(
                        "Invalid email or password."
                    )

                else:

                    status, user = verify_user(

                        login_email.strip(),

                        login_password

                    )

                    if status == "success":

                        st.session_state.current_user = user

                        st.session_state.analysis_history = (

                            load_user_history(
                                user["user_id"]
                            )

                        )

                        st.session_state.pop(
                            "latest_analysis",
                            None
                        )

                        st.session_state.pop(
                            "email_notice",
                            None
                        )

                        st.rerun()

                    elif status == "not_registered":

                        st.session_state["_auth_redirect"] = (
                            "Sign Up"
                        )

                        st.session_state["_auth_prefill"] = (

                            "auth_signup_email",

                            login_email.strip()

                        )

                        st.session_state["_auth_flash"] = (

                            "Please create an account first. "
                            "Sign up to access OfferShield AI."

                        )

                        st.rerun()

                    elif status == "invalid_password":

                        st.error(
                            "Invalid email or password."
                        )

                    else:

                        st.error(
                            "Login is temporarily unavailable. "
                            "Please check the database connection."
                        )

    # SIGNUP SCREEN

    else:

        st.subheader(
            "Create a New Account"
        )

        with st.form("signup_form"):

            signup_name = st.text_input(
                "Full Name"
            )

            signup_email = st.text_input(

                "Email Address",

                key="auth_signup_email"

            )

            signup_password = st.text_input(

                "Create Password",

                type="password"

            )

            confirm_password = st.text_input(

                "Confirm Password",

                type="password"

            )

            signup_button = st.form_submit_button(

                "Create Account",

                use_container_width=True

            )

            if signup_button:

                if not all([

                    signup_name.strip(),

                    signup_email.strip(),

                    signup_password,

                    confirm_password

                ]):

                    st.warning(
                        "Please fill all fields."
                    )

                elif not valid_email(
                    signup_email.strip()
                ):

                    st.warning(
                        "Please enter a valid email address."
                    )

                elif signup_password != confirm_password:

                    st.error(
                        "Passwords do not match."
                    )

                elif len(signup_password.encode("utf-8")) > 72:

                    st.warning(
                        "Please use a password of "
                        "at most 72 UTF-8 bytes."
                    )

                else:

                    success, message = create_user(

                        signup_name.strip(),

                        signup_email.strip(),

                        signup_password

                    )

                    if success:

                        st.session_state["_auth_redirect"] = (
                            "Login"
                        )

                        st.session_state["_auth_prefill"] = (

                            "auth_login_email",

                            signup_email.strip()

                        )

                        st.session_state["_auth_flash"] = (

                            "Account created successfully! "
                            "Please log in with your new account."

                        )

                        st.rerun()

                    else:

                        st.error(message)

        if flash:

            st.warning(flash)

    st.stop()


# ==========================================
# 12. LOGGED-IN USER SESSION
# ==========================================

else:

    col1, col2 = st.columns([4, 1])

    with col1:

        st.info(
            f"Logged in as: "
            f"{st.session_state.current_user['name']}"
        )

    with col2:

        if st.button(

            "🚪 Logout",

            use_container_width=True

        ):

            st.session_state.current_user = None

            st.session_state.analysis_history = []

            st.session_state.pop(
                "email_notice",
                None
            )

            st.session_state.pop(
                "auth_mode",
                None
            )

            st.session_state.pop(
                "_auth_flash",
                None
            )

            st.session_state["_auth_redirect"] = "Login"

            st.session_state.pop(
                "latest_analysis",
                None
            )

            st.session_state.pop(
                "navigation",
                None
            )

            st.rerun()

    if "analysis_history" not in st.session_state:

        st.session_state.analysis_history = (

            load_user_history(

                st.session_state.current_user["user_id"]

            )

        )


# ==========================================
# 13. SIDEBAR NAVIGATION
# ==========================================

def go_to_page(selected_page):

    st.session_state["navigation"] = selected_page


st.sidebar.title(
    "🛡️ OfferShield AI"
)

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

st.sidebar.divider()

st.sidebar.link_button(

    "Open LinkedIn",

    "https://www.linkedin.com/login",

    use_container_width=True,

    type="primary"

)


# ==========================================
# 14. LOAD SAVED MACHINE LEARNING MODELS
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

lr_threshold = artifacts[
    "logistic_regression_threshold"
]

rf_threshold = artifacts[
    "random_forest_threshold"
]


# ==========================================
# 15. APPLICATION RECOMMENDATION
# ==========================================

def get_application_recommendation(item):

    risk = item["Risk Level"]

    indicators = item["Suspicious Indicators"]

    if (

        risk == "High"

        or item.get("Model Prediction") == 1

    ):

        return (

            "High Risk: Avoid applying until the employer "
            "and job opportunity have been independently verified."

        )

    elif risk == "Medium" or indicators > 0:

        return (

            "Caution: Verify the company, recruiter and "
            "job details carefully before applying."

        )

    else:

        return (

            "Low Risk: You may apply for this job at "
            "your own risk after independently verifying "
            "the employer and job details."

        )


def show_application_recommendation(item):

    st.subheader(
        "Application Recommendation"
    )

    message = get_application_recommendation(item)

    if (

        item["Risk Level"] == "High"

        or item.get("Model Prediction") == 1

    ):

        st.error(message)

    elif (

        item["Risk Level"] == "Medium"

        or item["Suspicious Indicators"] > 0

    ):

        st.warning(message)

    else:

        st.success(message)


# ==========================================
# 16. PDF RISK DISTRIBUTION DONUT CHART
# ==========================================

def create_risk_distribution_chart(history):

    risks = (

        "High",

        "Medium",

        "Low"

    )

    counts = [

        sum(
            item.get("Risk Level") == risk
            for item in history
        )

        for risk in risks

    ]

    total = len(history)

    classified = sum(counts)

    chart_colors = [

        "#B91C1C",

        "#B45309",

        "#087F5B"

    ]

    drawing = Drawing(
        480,
        184
    )

    drawing.add(

        Rect(

            0, 0, 480, 184,

            rx=10,

            ry=10,

            fillColor=colors.HexColor("#F1F5F2"),

            strokeColor=colors.HexColor("#D5E3DA")

        )

    )

    drawing.add(

        String(

            20,

            164,

            "Risk Distribution",

            fontName="Helvetica-Bold",

            fontSize=13,

            fillColor=colors.HexColor("#202A25")

        )

    )

    if classified:

        pie = Pie()

        pie.x = 25

        pie.y = 15

        pie.width = 136

        pie.height = 136

        active = [

            (n, color)

            for n, color in zip(
                counts,
                chart_colors
            )

            if n

        ]

        pie.data = [

            n for n, color in active

        ]

        for index, (_, color) in enumerate(active):

            pie.slices[index].fillColor = (
                colors.HexColor(color)
            )

            pie.slices[index].strokeColor = (
                colors.HexColor("#F1F5F2")
            )

            pie.slices[index].strokeWidth = 1.5

        drawing.add(pie)

        drawing.add(

            Circle(

                93,

                83,

                42,

                fillColor=colors.HexColor("#F1F5F2"),

                strokeColor=None

            )

        )

        drawing.add(

            String(

                93,

                85,

                str(total),

                textAnchor="middle",

                fontName="Helvetica-Bold",

                fontSize=19,

                fillColor=colors.HexColor("#202A25")

            )

        )

        drawing.add(

            String(

                93,

                69,

                "Total",

                textAnchor="middle",

                fontName="Helvetica",

                fontSize=10,

                fillColor=colors.HexColor("#52665A")

            )

        )

    else:

        drawing.add(

            String(

                26,

                83,

                "No classified analyses",

                fontName="Helvetica",

                fontSize=10,

                fillColor=colors.HexColor("#52665A")

            )

        )

    for index, (risk, count, color) in enumerate(

        zip(
            risks,
            counts,
            chart_colors
        )

    ):

        y = 125 - index * 32

        percent = (

            count / total * 100

            if total

            else 0

        )

        drawing.add(

            Rect(

                195,

                y - 2,

                12,

                12,

                fillColor=colors.HexColor(color),

                strokeColor=None

            )

        )

        drawing.add(

            String(

                216,

                y,

                f"{risk} Risk",

                fontName="Helvetica-Bold",

                fontSize=11,

                fillColor=colors.HexColor("#202A25")

            )

        )

        drawing.add(

            String(

                454,

                y,

                f"{count} ({percent:.1f}%)",

                textAnchor="end",

                fontName="Helvetica",

                fontSize=11,

                fillColor=colors.HexColor("#202A25")

            )

        )

    if classified != total:

        drawing.add(

            String(

                195,

                18,

                f"Other / unclassified: {total - classified}",

                fontSize=9,

                fillColor=colors.HexColor("#52665A")

            )

        )

    return drawing


# ==========================================
# 17. PROFESSIONAL PDF REPORT GENERATOR
# ==========================================

def create_history_pdf(history, individual=False):

    pdf_buffer = io.BytesIO()

    title = (

        "Individual Job Analysis"

        if individual

        else "Analysis History"

    )

    doc = SimpleDocTemplate(

        pdf_buffer,

        pagesize=A4,

        rightMargin=42,

        leftMargin=42,

        topMargin=76,

        bottomMargin=58,

        title=f"OfferShield AI - {title}",

        author="Sakshi Gupta"

    )

    styles = getSampleStyleSheet()

    styles.add(

        ParagraphStyle(

            name="OSHeading",

            fontName="Helvetica-Bold",

            fontSize=18,

            leading=22,

            textColor=colors.HexColor("#087F5B"),

            spaceAfter=12

        )

    )

    styles.add(

        ParagraphStyle(

            name="OSSection",

            fontName="Helvetica-Bold",

            fontSize=12,

            leading=16,

            textColor=colors.HexColor("#087F5B"),

            spaceBefore=12,

            spaceAfter=6,

            keepWithNext=True

        )

    )

    styles.add(

        ParagraphStyle(

            name="OSBody",

            fontName="Helvetica",

            fontSize=10.5,

            leading=15,

            textColor=colors.HexColor("#202A25"),

            spaceAfter=6,

            splitLongWords=True

        )

    )

    styles.add(

        ParagraphStyle(

            name="OSNote",

            parent=styles["OSBody"],

            fontSize=9,

            leading=13,

            textColor=colors.HexColor("#52665A")

        )

    )

    story = []

    def para(value, style="OSBody"):

        safe = escape(

            str(value or ""),

            quote=False

        ).replace("\n", "<br/>")

        return Paragraph(

            safe,

            styles[style]

        )

    story.append(
        para(title, "OSHeading")
    )

    # ADD DONUT CHART TO COMPLETE HISTORY PDF

    if not individual:

        story.append(

            para(
                f"Total Analyses: {len(history)}"
            )

        )

        story.append(

            create_risk_distribution_chart(history)

        )

        story.append(
            Spacer(1, 16)
        )

    # DISPLAY ANALYSIS DETAILS

    for index, item in enumerate(

        history,

        start=1

    ):

        story.append(

            para(

                f"Analysis {index}",

                "OSSection"

            )

        )

        story.append(

            para(
                f"Date & Time: {item['Date & Time']}"
            )

        )

        story.append(

            para(
                f"Fraud Score: "
                f"{float(item['Fraud Score']):.2f}%"
            )

        )

        risk = item["Risk Level"]

        risk_color = RISK_COLORS.get(

            risk,

            "#202A25"

        )

        story.append(

            Paragraph(

                f'Risk Level: '
                f'<font color="{risk_color}">'
                f'<b>{escape(str(risk))}</b>'
                f'</font>',

                styles["OSBody"]

            )

        )

        story.append(

            para(

                f"Suspicious Keyword Indicators: "
                f"{item['Suspicious Indicators']}"

            )

        )

        # JOB DESCRIPTION

        story.append(

            para(
                "Job Description",
                "OSSection"
            )

        )

        story.append(

            para(
                item.get("Job Description", "")
            )

        )

        # SUSPICIOUS INDICATORS

        story.append(

            para(

                "Detected Suspicious Indicators",

                "OSSection"

            )

        )

        indicators = (
            item.get("Detected Indicators") or []
        )

        explanations = (
            item.get("Indicator Explanations") or {}
        )

        if indicators:

            for indicator in indicators:

                story.append(

                    para(

                        f"- {indicator}: "
                        f"{explanations.get(indicator, '')}"

                    )

                )

        else:

            story.append(

                para(
                    "No predefined suspicious keyword "
                    "indicators were detected."
                )

            )

        # JOB CREDIBILITY REASONS

        story.append(

            para(

                "Why is this job suspicious?",

                "OSSection"

            )

        )

        reasons, reconstructed = (
            credibility_for_record(item)
        )

        if reconstructed:

            story.append(

                para(

                    "Credibility checks recalculated "
                    "from this older saved description.",

                    "OSNote"

                )

            )

        if reasons:

            for reason in reasons:

                story.append(
                    para(f"- {reason}")
                )

        else:

            story.append(

                para(
                    "No additional missing-detail concerns "
                    "were detected by these rules."
                )

            )

        if risk == "High" and not indicators:

            story.append(

                para(

                    "The ML score can be high without "
                    "predefined keyword matches. These "
                    "checks do not establish the model's "
                    "exact prediction reason.",

                    "OSNote"

                )

            )

        story.append(

            para(

                CREDIBILITY_NOTE,

                "OSNote"

            )

        )

        # APPLICATION RECOMMENDATION IN PDF

        story.append(

            para(

                "Application Recommendation",

                "OSSection"

            )

        )

        story.append(

            para(

                get_application_recommendation(item)

            )

        )

        story.append(
            Spacer(1, 14)
        )

    # DISCLAIMER

    story.append(

        para(

            "Disclaimer",

            "OSSection"

        )

    )

    story.append(

        para(

            "OfferShield AI provides a Machine Learning "
            "risk assessment and separate text-based "
            "credibility checks. Neither establishes "
            "that a job is genuine or fraudulent. "
            "Verify the employer independently before "
            "making payments or sharing personal information.",

            "OSNote"

        )

    )

    # PDF HEADER AND FOOTER

    def page_decoration(pdf, document):

        width, height = A4

        pdf.saveState()

        pdf.setFillColor(
            colors.HexColor("#202A25")
        )

        pdf.rect(

            0,

            height - 51,

            width,

            51,

            fill=1,

            stroke=0

        )

        pdf.setFillColor(
            colors.white
        )

        pdf.setFont(

            "Helvetica-Bold",

            17

        )

        pdf.drawString(

            42,

            height - 31,

            "OfferShield AI"

        )

        pdf.setStrokeColor(

            colors.HexColor("#087F5B")

        )

        pdf.line(

            42,

            44,

            width - 42,

            44

        )

        pdf.setFillColor(

            colors.HexColor("#087F5B")

        )

        pdf.setFont(

            "Helvetica-Bold",

            9

        )

        pdf.drawString(

            42,

            29,

            "Presented by Sakshi Gupta"

        )

        pdf.setFont(

            "Helvetica",

            9

        )

        pdf.drawRightString(

            width - 42,

            29,

            f"Page {document.page}"

        )

        pdf.restoreState()

    doc.build(

        story,

        onFirstPage=page_decoration,

        onLaterPages=page_decoration

    )

    return pdf_buffer.getvalue()


# ==========================================
# 18. EMAIL CONFIGURATION
# ==========================================

def get_email_settings():

    try:

        settings = st.secrets["email"]

        sender = str(
            settings["sender"]
        ).strip()

        app_password = str(
            settings["app_password"]
        ).replace(" ", "")

        if valid_email(sender) and app_password:

            return sender, app_password

    except Exception:

        pass

    return None


# ==========================================
# 19. GET REGISTERED USER EMAIL
# ==========================================

def registered_email():

    user = st.session_state.get(
        "current_user"
    )

    if not user:

        return None

    email = user.get(
        "email"
    )

    if email and valid_email(email):

        return email

    connection = get_db_connection()

    if connection is None:

        return None

    cursor = connection.cursor(
        dictionary=True
    )

    try:

        cursor.execute(

            """
            SELECT email
            FROM users
            WHERE user_id = %s
            """,

            (user["user_id"],)

        )

        row = cursor.fetchone()

        email = row["email"] if row else None

        if email and valid_email(email):

            user["email"] = email

            return email

    except Exception:

        pass

    finally:

        cursor.close()

        connection.close()

    return None


# ==========================================
# 20. SEND ANALYSIS HISTORY PDF VIA EMAIL
# ==========================================

def send_history_email(
    pdf_data,
    expected_user_id,
    expected_email
):

    user = st.session_state.get(
        "current_user"
    )

    recipient = registered_email()

    if (

        not user

        or user["user_id"] != expected_user_id

        or recipient != expected_email

    ):

        st.session_state.email_notice = (

            "warning",

            "Email was not sent. Please log in again."

        )

        return

    settings = get_email_settings()

    if settings is None:

        st.session_state.email_notice = (

            "warning",

            "PDF download requested. Email is not configured."

        )

        return

    # PREVENT REPEATED EMAIL REQUESTS

    last_attempt = st.session_state.get(

        "last_email_attempt",

        0

    )

    now = time.monotonic()

    if last_attempt and now - last_attempt < 60:

        st.session_state.email_notice = (

            "warning",

            "PDF download requested. Please wait one minute "
            "before sending another email."

        )

        return

    if len(pdf_data) > 15 * 1024 * 1024:

        st.session_state.email_notice = (

            "warning",

            "PDF download requested. "
            "The report is too large to email."

        )

        return

    st.session_state.last_email_attempt = now

    sender, app_password = settings

    try:

        message = EmailMessage()

        message["Subject"] = (
            "OfferShield AI - Your Analysis History Report"
        )

        message["From"] = sender

        message["To"] = recipient

        message.set_content(

            "Hello,\n\n"

            "As requested, attached is your OfferShield AI "
            "analysis history report, including its risk "
            "distribution chart and detailed job analyses.\n\n"

            "Please independently verify employers before "
            "applying. A risk assessment is not proof of fraud.\n\n"

            "Thank you for using OfferShield AI.\n\n"

            "Presented by Sakshi Gupta"

        )

        message.add_attachment(

            pdf_data,

            maintype="application",

            subtype="pdf",

            filename=(
                "OfferShield_AI_Analysis_History.pdf"
            )

        )

        with smtplib.SMTP_SSL(

            "smtp.gmail.com",

            465,

            timeout=15,

            context=ssl.create_default_context()

        ) as server:

            server.login(

                sender,

                app_password

            )

            refused = server.send_message(message)

            if refused:

                raise RuntimeError(
                    "Recipient refused"
                )

        st.session_state.email_notice = (

            "success",

            f"Email accepted for delivery to {recipient}."

        )

    except Exception:

        st.session_state.email_notice = (

            "warning",

            "PDF download requested, but email could not "
            "be sent. Check the Gmail app password, "
            "connection and sender settings."

        )


# ==========================================
# 21. DOWNLOAD AND EMAIL BUTTON
# ==========================================

def history_download_button(pdf_data, key):

    recipient = registered_email()

    settings = get_email_settings()

    user = st.session_state.get(
        "current_user"
    )

    if recipient and settings and user:

        st.caption(

            f"A PDF copy will also be emailed to {recipient}."

        )

        st.download_button(

            label="📥 Download & Email History PDF",

            data=pdf_data,

            file_name=(
                "OfferShield_AI_Analysis_History.pdf"
            ),

            mime="application/pdf",

            use_container_width=True,

            key=key,

            on_click=send_history_email,

            args=(

                pdf_data,

                user["user_id"],

                recipient

            )

        )

        st.download_button(

            label="Download only (no email)",

            data=pdf_data,

            file_name=(
                "OfferShield_AI_Analysis_History.pdf"
            ),

            mime="application/pdf",

            use_container_width=True,

            key=key + "_only",

            on_click="ignore"

        )

    else:

        st.download_button(

            label="📄 Download History PDF",

            data=pdf_data,

            file_name=(
                "OfferShield_AI_Analysis_History.pdf"
            ),

            mime="application/pdf",

            use_container_width=True,

            key=key,

            on_click="ignore"

        )

        st.caption(

            "Email copy unavailable until email settings "
            "and account email are ready."

        )

    notice = st.session_state.pop(

        "email_notice",

        None

    )

    if notice:

        if notice[0] == "success":

            st.success(notice[1])

        else:

            st.warning(notice[1])


# ==========================================
# 22. DISPLAY INDIVIDUAL ANALYSIS RESULTS
# ==========================================

def render_analysis_result(item):

    st.divider()

    st.subheader(
        "📊 Analysis Results"
    )

    st.caption(
        "Results for the last submitted job description."
    )

    with st.expander(
        "View analyzed job description"
    ):

        st.write(
            item["Job Description"]
        )

    score = float(
        item["Fraud Score"]
    )

    risk = item["Risk Level"]

    indicators = (

        item.get("Detected Indicators") or []

    )

    st.progress(

        min(100, max(0, int(score)))

    )

    st.caption(

        f"Model Fraud Score: {score:.2f}%"

    )

    show_analysis_metrics(

        score,

        risk,

        item["Suspicious Indicators"]

    )

    st.subheader(
        "🚨 Risk Assessment"
    )

    if (

        item.get("Model Prediction") == 1

        or risk == "High"

    ):

        st.error(

            "Potentially fraudulent job posting. "
            "Verify the employer."

        )

    elif risk == "Medium" or indicators:

        st.warning(

            "Caution: Review the posting and "
            "verify the employer."

        )

    else:

        st.success(

            "Low Risk: You may apply for this job "
            "at your own risk after independently "
            "verifying the employer and job details."

        )

    show_indicators(item)

    show_credibility(item)

    show_application_recommendation(item)

    st.info(

        "This is a risk assessment, not proof of fraud. "
        "Independently verify the employer before "
        "sharing personal information or making payments."

    )

    st.download_button(

        label="📄 Download Analysis Report (PDF)",

        data=create_history_pdf(

            [item],

            individual=True

        ),

        file_name=(
            "OfferShield_AI_Analysis_Report.pdf"
        ),

        mime="application/pdf",

        use_container_width=True

    )


# ==========================================
# 23. DASHBOARD PAGE
# ==========================================

if page == "Dashboard":

    st.title(
        "🛡️ OfferShield AI"
    )

    st.caption(
        "AI-Powered Job Fraud Detection & Risk Assessment"
    )

    st.write(

        "Analyze job postings, review suspicious indicators, "
        "and keep track of your personal analysis history."

    )

    st.subheader(
        "📊 Dashboard Overview"
    )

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

    show_metrics([

        (

            "Total Analyses",

            total_analyses,

            "#087F5B"

        ),

        (

            "High Risk",

            high_risk,

            RISK_COLORS["High"]

        ),

        (

            "Medium Risk",

            medium_risk,

            RISK_COLORS["Medium"]

        ),

        (

            "Low Risk",

            low_risk,

            RISK_COLORS["Low"]

        ),

        (

            "Suspicious Indicators",

            total_indicators,

            "#087F5B"

        )

    ])

    st.divider()

    # RISK DISTRIBUTION DONUT CHART

    st.subheader(
        "📊 Risk Distribution"
    )

    if total_analyses > 0:

        risk_data = pd.DataFrame({

            "Risk Level": [

                "High",

                "Medium",

                "Low"

            ],

            "Count": [

                high_risk,

                medium_risk,

                low_risk

            ]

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

                "High": "#B91C1C",

                "Medium": "#B45309",

                "Low": "#087F5B"

            }

        )

        fig.update_traces(

            textposition="inside",

            textinfo="percent+label",

            textfont=dict(

                size=18,

                color="#FFFFFF"

            ),

            marker=dict(

                line=dict(

                    color="#F1F5F2",

                    width=3

                )

            )

        )

        fig.update_layout(

            showlegend=True,

            font=dict(

                size=18,

                color="#202A25"

            ),

            paper_bgcolor="#F1F5F2",

            plot_bgcolor="#F1F5F2",

            legend=dict(

                orientation="h",

                x=0.5,

                xanchor="center",

                y=-0.08

            ),

            annotations=[

                dict(

                    text=str(total_analyses),

                    x=0.5,

                    y=0.5,

                    font_size=34,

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

    # RECENT ANALYSES

    st.subheader(
        "🕒 Recent Analysis Summary"
    )

    if st.session_state.analysis_history:

        recent_analyses = (

            st.session_state.analysis_history[:3]

        )

        for item in recent_analyses:

            col1, col2, col3 = st.columns(3)

            col1.caption(
                "Date & Time"
            )

            col1.write(
                item["Date & Time"]
            )

            col2.caption(
                "Fraud Score"
            )

            col2.write(

                f'{float(item["Fraud Score"]):.2f}%'

            )

            col3.caption(
                "Risk Level"
            )

            if item["Risk Level"] == "High":

                col3.error("High Risk")

            elif item["Risk Level"] == "Medium":

                col3.warning("Medium Risk")

            else:

                col3.success("Low Risk")

            st.divider()

    else:

        st.info(
            "No recent analyses available."
        )

    # KEY FEATURES

    st.subheader(
        "✨ Key Features"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown(
            "### 🤖 AI Detection"
        )

        st.write(

            "Machine Learning-based job fraud "
            "risk assessment."

        )

    with col2:

        st.markdown(
            "### 🔎 Credibility Assessment"
        )

        st.write(

            "Identify suspicious indicators and "
            "missing employer information."

        )

    with col3:

        st.markdown(
            "### 📄 PDF Reports"
        )

        st.write(

            "Download individual reports and complete "
            "analysis history with charts and email delivery."

        )

    st.divider()

    # QUICK ACCESS

    st.subheader(
        "🚀 Quick Access"
    )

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

            history_download_button(

                pdf_data,

                key="dashboard_history_pdf"

            )

        else:

            st.button(

                "📄 Download History PDF",

                use_container_width=True,

                disabled=True

            )


# ==========================================
# 24. ABOUT PAGE
# ==========================================

elif page == "About":

    st.title(
        "ℹ️ About OfferShield AI"
    )

    st.write("""

    OfferShield AI is an AI-powered job fraud detection
    application developed to help job seekers assess
    suspicious job postings.

    It uses Natural Language Processing and Machine
    Learning to analyze job descriptions and identify
    patterns commonly associated with fraudulent jobs.

    A separate credibility assessment identifies potentially
    missing employer information and recruitment details
    to support informed verification.

    Users can access personalized analysis history and
    download detailed PDF reports containing risk
    distribution charts and application recommendations.

    """)

    st.subheader(
        "🎯 Project Objective"
    )

    st.write(

        "To help job seekers make more informed "
        "decisions before applying for job opportunities."

    )

    st.subheader(
        "⚙️ Technologies Used"
    )

    st.write("""

    - Python
    - Streamlit
    - Machine Learning
    - Natural Language Processing
    - TF-IDF
    - Random Forest
    - Logistic Regression
    - MySQL
    - Pandas
    - Plotly
    - Bcrypt
    - ReportLab
    - Regular Expressions
    - SMTP Email Integration

    """)

    st.info(

        "Disclaimer: OfferShield AI provides a risk "
        "assessment and credibility checks. Its results "
        "are not proof that a job is genuine or fraudulent."

    )


# ==========================================
# 25. ANALYZE JOB PAGE
# ==========================================

elif page == "Analyze Job":

    st.title(
        "🔍 Analyze Job Posting"
    )

    st.write(

        "Paste a job description below to analyze "
        "its fraud risk and credibility."

    )

    job_description = st.text_area(

        "Enter Job Description",

        height=250,

        placeholder=(
            "Paste the complete job description here..."
        )

    )

    if st.button(

        "🔍 Analyze Job",

        use_container_width=True

    ):

        if not job_description.strip():

            st.warning(
                "Please enter a job description."
            )

        else:

            with st.spinner(
                "Analyzing job description..."
            ):

                # TEXT CLEANING

                cleaned_text = re.sub(

                    r"\s+",

                    " ",

                    job_description.lower()

                ).strip()

                # ML PREDICTION

                text_vector = tfidf.transform(

                    [cleaned_text]

                )

                fraud_probability = (

                    rf_model.predict_proba(

                        text_vector

                    )[0][1]

                )

                fraud_percentage = (

                    fraud_probability * 100

                )

                prediction = (

                    1

                    if fraud_probability >= rf_threshold

                    else 0

                )

                # RISK CLASSIFICATION

                if fraud_probability >= 0.4:

                    risk_level = "High"

                elif fraud_probability >= 0.2:

                    risk_level = "Medium"

                else:

                    risk_level = "Low"

                # SUSPICIOUS KEYWORDS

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

                        "Fee-related wording was found. "
                        "Verify whether payment is "
                        "actually requested.",

                    "Unrealistic Salary":

                        "Salary-related promotional wording "
                        "was found. Check the compensation "
                        "details.",

                    "No Interview Required":

                        "Wording about selection or interviews "
                        "was found. Verify the actual "
                        "recruitment process.",

                    "Suspicious Communication":

                        "WhatsApp or Telegram was mentioned. "
                        "Confirm whether the recruiter uses "
                        "authorized communication channels.",

                    "Unrealistic Promises":

                        "Wording about experience, work hours "
                        "or guaranteed employment was found. "
                        "Check its context."

                }

                found_indicators = []

                for category, keywords in (

                    suspicious_keywords.items()

                ):

                    for keyword in keywords:

                        if keyword in cleaned_text:

                            if category not in found_indicators:

                                found_indicators.append(
                                    category
                                )

                            break

                # JOB CREDIBILITY ASSESSMENT

                credibility_reasons = (

                    assess_job_credibility(

                        job_description

                    )

                )

                analysis_time = datetime.now().strftime(

                    "%d-%m-%Y %I:%M:%S %p"

                )

                # COMPLETE ANALYSIS RECORD

                analysis_record = {

                    "Date & Time":
                        analysis_time,

                    "Fraud Score": round(

                        fraud_percentage,

                        2

                    ),

                    "Risk Level":
                        risk_level,

                    "Suspicious Indicators": len(

                        found_indicators

                    ),

                    "Job Description":
                        job_description,

                    "Detected Indicators":
                        found_indicators,

                    "Indicator Explanations":
                        indicator_explanations,

                    "Credibility Reasons":
                        credibility_reasons,

                    "Credibility Reconstructed":
                        False,

                    "Model Prediction":
                        prediction

                }

                # SAVE ADDITIONAL REASONS IN JSON COLUMN

                stored_explanations = {

                    **indicator_explanations,

                    CREDIBILITY_KEY: {

                        "version": 1,

                        "reasons":
                            credibility_reasons

                    }

                }

                # SAVE ANALYSIS TO MYSQL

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

                                st.session_state.current_user[
                                    "user_id"
                                ],

                                round(
                                    fraud_percentage,
                                    2
                                ),

                                risk_level,

                                len(found_indicators),

                                job_description,

                                json.dumps(
                                    found_indicators
                                ),

                                json.dumps(
                                    stored_explanations
                                )

                            )

                        )

                        connection.commit()

                        st.session_state.analysis_history = (

                            load_user_history(

                                st.session_state.current_user[
                                    "user_id"
                                ]

                            )

                        )

                        cursor.close()

                    except Exception as error:

                        st.error(
                            f"Could not save analysis: {error}"
                        )

                    finally:

                        connection.close()

                # RETAIN LATEST ANALYSIS

                st.session_state.latest_analysis = (

                    analysis_record

                )

    if st.session_state.get("latest_analysis"):

        render_analysis_result(

            st.session_state.latest_analysis

        )


# ==========================================
# 26. ANALYSIS HISTORY PAGE
# ==========================================

elif page == "Analysis History":

    st.title(
        "📜 Analysis History"
    )

    if st.session_state.analysis_history:

        # COMPLETE HISTORY PDF WITH DONUT CHART

        pdf_buffer = create_history_pdf(

            st.session_state.analysis_history

        )

        # DOWNLOAD AND EMAIL HISTORY PDF

        history_download_button(

            pdf_buffer,

            key="history_page_pdf"

        )

        st.divider()

        # DISPLAY EVERY SAVED ANALYSIS

        for index, item in enumerate(

            st.session_state.analysis_history

        ):

            with st.expander(

                f"Analysis {index + 1} - "
                f"{item['Date & Time']} | "
                f"{item['Risk Level']} Risk | "
                f"{item['Suspicious Indicators']} Indicators",

                expanded=True

            ):

                show_analysis_metrics(

                    item["Fraud Score"],

                    item["Risk Level"],

                    item["Suspicious Indicators"]

                )

                st.subheader(
                    "Job Description"
                )

                st.write(
                    item["Job Description"]
                )

                # SAVED SUSPICIOUS INDICATORS

                show_indicators(item)

                # SAVED CREDIBILITY REASONS

                show_credibility(item)

                # APPLICATION RECOMMENDATION

                show_application_recommendation(item)

                # INDIVIDUAL DOWNLOAD

                st.download_button(

                    label="📄 Download this Analysis (PDF)",

                    data=create_history_pdf(

                        [item],

                        individual=True

                    ),

                    file_name=(

                        f"OfferShield_AI_Analysis_{index + 1}.pdf"

                    ),

                    mime="application/pdf",

                    key=f"history_pdf_{index}",

                    use_container_width=True

                )

        st.divider()

        # CLEAR USER-SPECIFIC HISTORY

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

                            st.session_state.current_user[
                                "user_id"
                            ],

                        )

                    )

                    connection.commit()

                    st.session_state.analysis_history = []

                    st.session_state.pop(

                        "latest_analysis",

                        None

                    )

                    cursor.close()

                    st.success(

                        "Your analysis history has "
                        "been cleared successfully."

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
            "Analyze a job posting to see "
            "your saved history here."

        )