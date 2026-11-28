
import html
import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000/predict"

st.set_page_config(
    page_title="Kestrel Home | AI Service Routing",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="collapsed"
)

if "prediction_result" not in st.session_state:
    st.session_state.prediction_result = None

if "submitted_request" not in st.session_state:
    st.session_state.submitted_request = None

st.markdown("""
<style>

.stApp {
    background-color: #f4f7fb;
    color: #263746;
}

.block-container {
    max-width: 1350px;
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

.stApp p,
.stApp label,
.stApp .stMarkdown {
    color: #263746;
}

h1, h2, h3, h4, h5 {
    color: #17334d !important;
}

.header-box {
    background: linear-gradient(120deg, #102b46, #176b68);
    padding: 28px 34px;
    border-radius: 15px;
    margin-bottom: 24px;
}

.header-box h1 {
    color: #ffffff !important;
    font-size: 32px;
    font-weight: 750;
    margin-bottom: 7px;
}

.header-box p {
    color: #e0eeee !important;
    font-size: 14px;
    margin-bottom: 3px;
}

.section-title {
    color: #17334d !important;
    font-size: 21px;
    font-weight: 700;
    margin-bottom: 8px;
}

.stTextArea label,
.stTextInput label,
.stSelectbox label {
    color: #17334d !important;
    font-weight: 600;
}

.stTextArea textarea,
.stTextInput input {
    background-color: #ffffff !important;
    color: #263746 !important;
    border: 1px solid #cbd5df !important;
    border-radius: 8px !important;
}

.stTextArea textarea::placeholder,
.stTextInput input::placeholder {
    color: #8996a3 !important;
    opacity: 1;
}

.stSelectbox div[data-baseweb="select"] {
    background-color: #ffffff !important;
    color: #263746 !important;
}

.stSelectbox div[data-baseweb="select"] * {
    color: #263746 !important;
}

div.stFormSubmitButton > button {
    background-color: #147d70 !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 9px !important;
    padding: 11px 20px !important;
    font-weight: 650 !important;
    width: 100%;
}

div.stFormSubmitButton > button:hover {
    background-color: #105e55 !important;
    color: #ffffff !important;
}

.result-box {
    background-color: #e9f6f2;
    border: 1px solid #b8e2d5;
    border-left: 5px solid #16856b;
    padding: 20px;
    border-radius: 12px;
    margin-top: 10px;
}

.result-label {
    color: #477366 !important;
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.result-team {
    color: #105d4c !important;
    font-size: 25px;
    font-weight: 750;
    margin-top: 8px;
}

.info-note {
    background-color: #fff8e8;
    border: 1px solid #f0dfb7;
    padding: 14px;
    border-radius: 9px;
    color: #70551c !important;
    font-size: 13px;
}

.info-note b {
    color: #70551c !important;
}

.empty-result {
    background-color: #ffffff;
    border: 1px dashed #b9c8d5;
    border-radius: 12px;
    padding: 35px 20px;
    text-align: center;
    margin-top: 10px;
}

.empty-result h3 {
    color: #526779 !important;
    font-size: 19px;
}

.empty-result p {
    color: #8493a1 !important;
    font-size: 13px;
}

.feature-card {
    background-color: #ffffff;
    border: 1px solid #dce4ec;
    border-radius: 11px;
    padding: 17px;
    min-height: 125px;
}

.feature-card h4 {
    color: #176b68 !important;
    font-size: 16px;
}

.feature-card p {
    color: #536779 !important;
    font-size: 13px;
}

.footer-text {
    color: #718096 !important;
    text-align: center;
    font-size: 13px;
    padding: 12px 0;
}

</style>
""", unsafe_allow_html=True)


# Application header
st.markdown("""
<div class="header-box">
    <h1>🏠 Kestrel Home</h1>
    <p><b>AI-Powered Service Request Routing</b></p>
    <p>Intelligent assistance for faster and more consistent customer service assignment</p>
</div>
""", unsafe_allow_html=True)


# Two-column application layout
left_column, right_column = st.columns(
    [1, 1],
    gap="large"
)


# Customer request form
with left_column:

    st.markdown(
        '<div class="section-title">Customer Request Details</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Enter the customer information to identify the appropriate service team."
    )

    with st.form("service_request_form"):

        request_text = st.text_area(
            "Customer Message",
            placeholder="Describe the customer's issue or request...",
            height=155
        )

        channel = st.selectbox(
            "Contact Channel",
            ["chat", "ivr", "whatsapp"]
        )

        product_family = st.text_input(
            "Product Family",
            placeholder="Example: Washing Machine"
        )

        warranty_status = st.text_input(
            "Warranty Status",
            placeholder="Example: In Warranty"
        )

        source = st.selectbox(
            "Request Source",
            ["CRM", "Zoho"]
        )

        submitted = st.form_submit_button(
            "Predict Service Team"
        )

    if submitted:

        st.session_state.prediction_result = None
        st.session_state.submitted_request = None

        if not request_text.strip():

            st.warning("Please enter a customer message.")

        elif not product_family.strip():

            st.warning("Please enter the product family.")

        elif not warranty_status.strip():

            st.warning("Please enter the warranty status.")

        else:

            payload = {
                "request_text": request_text.strip(),
                "channel": channel,
                "product_family": product_family.strip(),
                "warranty_status": warranty_status.strip(),
                "source": source
            }

            try:

                with st.spinner("Analysing customer request..."):

                    response = requests.post(
                        API_URL,
                        json=payload,
                        timeout=30
                    )

                response.raise_for_status()

                result = response.json()

                required_fields = [
                    "predicted_team",
                    "reasons",
                    "decision_margin",
                    "review_status",
                    "note"
                ]

                if not all(field in result for field in required_fields):
                    raise ValueError("Incomplete API response.")

                st.session_state.prediction_result = result

                st.session_state.submitted_request = payload

            except requests.exceptions.ConnectionError:

                st.error(
                    "Cannot connect to the API. "
                    "Please ensure FastAPI is running."
                )

            except requests.exceptions.Timeout:

                st.error(
                    "The prediction request timed out. Please try again."
                )

            except requests.exceptions.RequestException as error:

                st.error("Prediction request failed: " + str(error))

            except (KeyError, ValueError, TypeError):

                st.error(
                    "The API returned an unexpected response. "
                    "Please check the backend."
                )


# Prediction results in the same row
with right_column:

    st.markdown(
        '<div class="section-title">Prediction Results</div>',
        unsafe_allow_html=True
    )

    st.write(
        "The predicted service team and supporting information appear here."
    )

    if st.session_state.prediction_result is not None:

        result = st.session_state.prediction_result

        submitted_data = st.session_state.submitted_request

        safe_team = html.escape(str(result["predicted_team"]))

        st.markdown(
            f"""
            <div class="result-box">
                <div class="result-label">
                    Predicted Service Team
                </div>
                <div class="result-team">
                    {safe_team}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("#### Review Status")

        if result["review_status"] == "Manual review recommended":

            st.warning(result["review_status"])

        else:

            st.success(result["review_status"])

        st.metric(
            "Decision Margin",
            result["decision_margin"]
        )

        st.markdown("#### Why Was This Team Predicted?")

        for reason in result["reasons"]:

            st.markdown("- " + str(reason))

        with st.expander("View Submitted Request Details"):

            st.write(
                "**Customer Message:**",
                submitted_data["request_text"]
            )

            st.write(
                "**Contact Channel:**",
                submitted_data["channel"]
            )

            st.write(
                "**Product Family:**",
                submitted_data["product_family"]
            )

            st.write(
                "**Warranty Status:**",
                submitted_data["warranty_status"]
            )

            st.write(
                "**Request Source:**",
                submitted_data["source"]
            )

        st.caption(result["note"])

        st.info(
            "This prediction is generated by a machine learning model. "
            "It is not a guarantee of correct routing. "
            "Verify the assignment against the service policy."
        )

    else:

        st.markdown("""
        <div class="empty-result">
            <h3>📊 Prediction Will Appear Here</h3>
            <p>Enter the customer request on the left and click
            Predict Service Team to view the result.</p>
        </div>
        """, unsafe_allow_html=True)


# How it works section
st.divider()

st.markdown(
    '<div class="section-title">How It Works</div>',
    unsafe_allow_html=True
)

step_one, step_two, step_three = st.columns(3, gap="medium")

with step_one:

    st.markdown("""
    <div class="feature-card">
        <h4>01 · Request Analysis</h4>
        <p>The system analyses the customer's message and request details.</p>
    </div>
    """, unsafe_allow_html=True)

with step_two:

    st.markdown("""
    <div class="feature-card">
        <h4>02 · AI Classification</h4>
        <p>The trained TF-IDF and LinearSVC model identifies the most likely service team.</p>
    </div>
    """, unsafe_allow_html=True)

with step_three:

    st.markdown("""
    <div class="feature-card">
        <h4>03 · Routing Recommendation</h4>
        <p>The predicted team and supporting information are displayed for employee review.</p>
    </div>
    """, unsafe_allow_html=True)


# Human oversight information
st.markdown("""
<div class="info-note">
    <b>Human Oversight</b><br><br>
    Predictions are recommendations, not guaranteed decisions.
    Service employees should verify the routing assignment,
    especially for ambiguous or complex requests.
</div>
""", unsafe_allow_html=True)


# Footer
st.divider()

st.markdown("""
<div class="footer-text">
    Kestrel Home | AI Service Routing Prototype | Powered by Machine Learning
</div>
""", unsafe_allow_html=True)
