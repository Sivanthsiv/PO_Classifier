import json
import streamlit as st
from classifier import classify_po

st.set_page_config(page_title="PO Category Classifier", layout="centered")

st.title("PO L1-L2-L3 Classifier")
st.caption("Classify purchase order text into a structured category hierarchy.")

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
    st.subheader("Result")
    st.json(st.session_state.last_result)
elif st.session_state.last_error:
    st.subheader("Raw response")
    st.error("The model response was not valid JSON.")
    st.code(st.session_state.last_error)
