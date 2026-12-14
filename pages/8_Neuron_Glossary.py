
import streamlit as st

from src.theme import apply_theme


# ---------- PAGE SETUP ----------

st.set_page_config(
    page_title="Neuron Glossary",
    layout="wide"
)

apply_theme()


# ---------- HEADER ----------

st.title("Neuroscience glossary")

st.caption(
    "An interactive dictionary of neuronal electrical activity "
    "and the Hodgkin–Huxley model."
)

st.divider()


# ---------- GLOSSARY DATABASE ----------

glossary = {

    "Action Potential": {
        "category": "Electrical activity",
        "definition": "A rapid, temporary change in the electrical potential across a neuron's membrane.",
        "details": "It involves depolarisation followed by repolarisation and often hyperpolarisation.",
        "example": "A strong enough stimulus can trigger an action potential."
    },

    "Membrane Potential": {
        "category": "Electrical activity",
        "definition": "The voltage difference between the inside and outside of a cell membrane.",
        "details": "It results from unequal ion distributions and selective membrane permeability.",
        "example": "The resting potential in our model is approximately -65 mV."
    },

    "Depolarisation": {
        "category": "Action potential stages",
        "definition": "A change in membrane potential that makes the inside of the cell less negative.",
        "details": "In a typical neuronal action potential, sodium entry contributes strongly to this stage.",
        "example": "Opening voltage-gated sodium channels causes rapid depolarisation."
    },

    "Repolarisation": {
        "category": "Action potential stages",
        "definition": "The return of membrane potential towards its resting negative value after depolarisation.",
        "details": "Sodium channel inactivation and increased potassium conductance contribute to repolarisation.",
        "example": "Potassium ions moving out of the neuron help repolarise the membrane."
    },

    "Hyperpolarisation": {
        "category": "Action potential stages",
        "definition": "A temporary change in which the membrane becomes more negative than its resting potential.",
        "details": "It commonly occurs because voltage-gated potassium channels close gradually.",
        "example": "The membrane may briefly become more negative than -65 mV."
    },

    "Sodium Channel": {
        "category": "Ion channels",
        "definition": "A membrane protein that allows sodium ions to cross the cell membrane.",
        "details": "Voltage-gated sodium channels have activation and inactivation processes.",
        "example": "Sodium channel activation contributes to the rising phase of an action potential."
    },

    "Potassium Channel": {
        "category": "Ion channels",
        "definition": "A membrane protein that allows potassium ions to cross the cell membrane.",
        "details": "Voltage-gated potassium channels contribute to repolarisation.",
        "example": "Potassium efflux helps bring the membrane potential back towards rest."
    },

    "Conductance": {
        "category": "Electrical properties",
        "definition": "A measure of how easily electrical current can pass through an ion channel pathway.",
        "details": "Greater conductance means a pathway can carry more current for the same driving force.",
        "example": "The Hodgkin–Huxley model uses maximum sodium conductance and potassium conductance."
    },

    "Threshold Potential": {
        "category": "Electrical activity",
        "definition": "The membrane potential region at which regenerative depolarisation can initiate an action potential.",
        "details": "It depends on the state of ion channels and other cellular conditions.",
        "example": "A stimulus below threshold may produce only a small voltage change."
    },

    "Refractory Period": {
        "category": "Electrical activity",
        "definition": "A period after an action potential during which another action potential is impossible or more difficult to initiate.",
        "details": "It includes absolute and relative refractory periods.",
        "example": "During the absolute refractory period, a second action potential cannot be initiated."
    },

    "Gating Variables": {
        "category": "Hodgkin-Huxley model",
        "definition": "Variables that describe the activation and inactivation behaviour of ion channels.",
        "details": "The model uses m, h and n to represent sodium activation, sodium inactivation and potassium activation.",
        "example": "The sodium opening fraction is represented by m³h."
    },

    "Hodgkin-Huxley Model": {
        "category": "Hodgkin-Huxley model",
        "definition": "A mathematical model describing how ionic currents generate action potentials.",
        "details": "It describes membrane voltage using sodium, potassium and leak currents.",
        "example": "Our simulator uses this model to generate action potential graphs."
    },

    "Ionic Current": {
        "category": "Electrical properties",
        "definition": "Electrical current produced by the movement of charged ions across a membrane.",
        "details": "Sodium, potassium and leak currents contribute to the membrane voltage.",
        "example": "The model calculates sodium current and potassium current separately."
    },

    "Reversal Potential": {
        "category": "Electrical properties",
        "definition": "The membrane voltage at which the net current carried by a particular ion is zero.",
        "details": "It depends on the ion's concentration gradient and electrical gradient.",
        "example": "The model uses +50 mV as the sodium reversal potential."
    }

}


# ---------- SEARCH AND FILTER ----------

st.subheader("Explore scientific terms")

search_term = st.text_input(
    "Search the glossary",
    placeholder="Try sodium, conductance or action potential..."
)

categories = sorted(
    set(item["category"] for item in glossary.values())
)

selected_category = st.selectbox(
    "Filter by topic",
    ["All topics"] + categories
)


# ---------- FILTER TERMS ----------

filtered_terms = []

for term, information in glossary.items():

    matches_search = (
        search_term.lower() in term.lower()
        or search_term.lower() in information["definition"].lower()
        or search_term.lower() in information["details"].lower()
        or search_term.lower() in information["example"].lower()
    )

    matches_category = (
        selected_category == "All topics"
        or information["category"] == selected_category
    )

    if matches_search and matches_category:

        filtered_terms.append(term)


# ---------- DISPLAY RESULTS ----------

st.divider()

st.write(f"**{len(filtered_terms)} terms found**")

if filtered_terms:

    for term in filtered_terms:

        information = glossary[term]

        with st.expander(term):

            st.caption(information["category"])

            st.markdown("**Definition**")

            st.write(information["definition"])

            st.markdown("**More details**")

            st.write(information["details"])

            st.markdown("**Example**")

            st.info(information["example"])

else:

    st.info(
        "No matching terms found. Try another search or topic."
    )


# ---------- FOOTER ----------

st.divider()

st.caption(
    "Neuroscience glossary | Action Potential Explorer"
)
