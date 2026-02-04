import json
import streamlit as st
from classifier import classify_po

st.set_page_config(page_title="PO Category Classifier", layout="centered")

st.markdown(
    """
    <style>
    :root {
        --ink: #1b1b1b;
        --muted: #5b5f66;
        --accent: #0b4f6c;
        --accent-2: #f7b32b;
        --panel: #f7f2e7;
        --panel-2: #e9f1f5;
        --border: #d9d2c3;
        --shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
    }

    .stApp {
        background: radial-gradient(1200px circle at 20% 20%, #fff7e6 0%, #f4f2ef 45%, #edf4f8 100%);
        color: var(--ink);
    }

    h1, h2, h3, h4 {
        letter-spacing: -0.02em;
    }

    .hero {
        background: linear-gradient(120deg, var(--panel) 0%, var(--panel-2) 100%);
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 22px 24px;
        box-shadow: var(--shadow);
        margin-bottom: 18px;
    }

    .hero-title {
        font-size: 1.8rem;
        font-weight: 700;
        margin-bottom: 4px;
    }

    .hero-sub {
        color: var(--muted);
        font-size: 0.98rem;
    }

    .pill {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 999px;
        background: rgba(11, 79, 108, 0.12);
        color: var(--accent);
        font-weight: 600;
        font-size: 0.75rem;
        margin-bottom: 8px;
    }

    .section-title {
        font-size: 1.1rem;
        font-weight: 700;
        margin: 18px 0 6px 0;
    }

    .helper {
        color: var(--muted);
        font-size: 0.88rem;
        margin-bottom: 6px;
    }

    .result-card {
        background: #ffffff;
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 18px;
        box-shadow: var(--shadow);
    }

    .stButton > button[kind="primary"] {
        background: var(--accent);
        border: 1px solid var(--accent);
        color: #ffffff;
        font-weight: 600;
        padding: 0.5rem 1.2rem;
        border-radius: 12px;
    }

    .stButton > button {
        border-radius: 12px;
        border: 1px solid var(--border);
        background: #ffffff;
        font-weight: 600;
    }

    .stTextArea textarea,
    .stTextInput input {
        border-radius: 12px;
        border: 1px solid var(--border);
    }

    .st-expander {
        border-radius: 14px;
        border: 1px solid var(--border);
        background: #ffffff;
    }

    @media (prefers-reduced-motion: no-preference) {
        .hero {
            animation: floatIn 0.6s ease-out;
        }
        .result-card {
            animation: liftIn 0.45s ease-out;
        }
    }

    @keyframes floatIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @keyframes liftIn {
        from { opacity: 0; transform: translateY(8px); }
        to { opacity: 1; transform: translateY(0); }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <div class="pill">Procurement Intelligence</div>
        <div class="hero-title">PO Category Classifier</div>
        <div class="hero-sub">Turn purchase order language into an L1-L2-L3 category path you can trust.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

if "last_result" not in st.session_state:
    st.session_state.last_result = None
if "last_error" not in st.session_state:
    st.session_state.last_error = None

with st.expander("Examples", expanded=False):
    st.write("Pick an example to prefill the description.")
    col_a, col_b = st.columns(2)
    if col_a.button("Office supplies"):
        st.session_state.example_description = "Printer paper, toner cartridges, and office stationery."
        st.session_state.example_supplier = "Staples"
    if col_b.button("IT services"):
        st.session_state.example_description = "Monthly cloud hosting and managed database services."
        st.session_state.example_supplier = "AWS"

default_description = st.session_state.get("example_description", "")
default_supplier = st.session_state.get("example_supplier", "")

st.markdown("<div class='section-title'>Input details</div>", unsafe_allow_html=True)
st.markdown(
    "<div class='helper'>Include what is being purchased, how it will be used, and any service duration.</div>",
    unsafe_allow_html=True,
)

po_description = st.text_area(
    "PO Description",
    height=140,
    placeholder="Describe the purchase order in plain language...",
    value=default_description,
)

supplier = st.text_input("Supplier (optional)", value=default_supplier)

action_col, clear_col = st.columns([1, 1])
with action_col:
    classify_clicked = st.button("Classify", type="primary")
with clear_col:
    if st.button("Clear"):
        st.session_state.example_description = ""
        st.session_state.example_supplier = ""
        st.session_state.last_result = None
        st.session_state.last_error = None
        st.experimental_rerun()

if classify_clicked:
    if not po_description.strip():
        st.warning("Please enter a PO description.")
    else:
        with st.spinner("Classifying..."):
            result = classify_po(po_description, supplier or "Not provided")

        try:
            st.session_state.last_result = json.loads(result)
            st.session_state.last_error = None
        except Exception:
            st.session_state.last_result = None
            st.session_state.last_error = result

if st.session_state.last_result is not None:
    st.markdown("<div class='section-title'>Result</div>", unsafe_allow_html=True)
    with st.container():
        st.markdown("<div class='result-card'>", unsafe_allow_html=True)
        st.json(st.session_state.last_result)
        st.markdown("</div>", unsafe_allow_html=True)
elif st.session_state.last_error:
    st.markdown("<div class='section-title'>Raw response</div>", unsafe_allow_html=True)
    st.error("The model response was not valid JSON.")
    st.code(st.session_state.last_error)
