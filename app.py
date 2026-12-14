
import streamlit as st
import pandas as pd
import numpy as np

from src.theme import apply_theme
from src.simulator import run_simulation


# ---------------------------------
# Page configuration
# ---------------------------------

st.set_page_config(
    page_title="Action Potential Explorer",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_theme()


# ---------------------------------
# Sidebar
# ---------------------------------

st.sidebar.title("Action potential explorer")
st.sidebar.caption("Computational neuroscience")

st.sidebar.divider()

st.sidebar.caption(
    "Select a laboratory section from the navigation menu."
)


# ---------------------------------
# Homepage introduction
# ---------------------------------

st.title("Action potential explorer")

st.caption(
    "Explore how sodium and potassium conductance "
    "shape neuronal electrical activity."
)

st.write(
    "Change the stimulus and ion channel conductance "
    "to investigate how a neuron generates an action potential."
)

st.divider()


# ---------------------------------
# Real Hodgkin-Huxley simulation preview
# ---------------------------------

st.subheader("Action potential preview")

st.caption(
    "A sample response generated using the Hodgkin–Huxley model."
)

# Run the actual simulation
simulation = run_simulation(
    I_amp=10.0,
    g_Na_value=120.0,
    g_K_value=36.0,
    stim_start=10.0,
    stim_duration=30.0,
    t_end=60.0
)

time = simulation["time"]
voltage = simulation["voltage"]

# Display graph using the selected website theme
from src.visualizations import create_voltage_plot

st.pyplot(
    create_voltage_plot(simulation),
    use_container_width=True
)

st.caption(
    "The sample stimulus is applied from 10 ms to 40 ms."
)


# ---------------------------------
# Simulation measurements
# ---------------------------------

baseline_voltage = np.mean(voltage[time < 10.0])

peak_index = np.argmax(voltage)

peak_voltage = voltage[peak_index]

peak_time = time[peak_index]

col1, col2, col3 = st.columns(3)

col1.metric(
    "Resting potential",
    f"{baseline_voltage:.2f} mV"
)

col2.metric(
    "Peak voltage",
    f"{peak_voltage:.2f} mV"
)

col3.metric(
    "Time to peak",
    f"{peak_time:.2f} ms"
)


# ---------------------------------
# What you can explore
# ---------------------------------

st.divider()

st.subheader("Explore the laboratory")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Neuron simulations**")
    st.write(
        "Run simulations and investigate how stimulus "
        "strength and ion channel conductance affect "
        "membrane voltage."
    )

    st.markdown("**Scientific analysis**")
    st.write(
        "Examine ionic currents, gating variables, "
        "and sodium and potassium channel activity."
    )

with col2:
    st.markdown("**Experiment comparison**")
    st.write(
        "Compare neuronal responses under different "
        "experimental conditions."
    )

    st.markdown("**Research tools**")
    st.write(
        "Record experiments, explore neuroscience "
        "concepts, and generate experiment reports."
    )


# ---------------------------------
# Model information
# ---------------------------------

st.divider()

st.subheader("The model")

st.write(
    "The Hodgkin–Huxley model describes how changes in "
    "voltage-dependent sodium and potassium conductances "
    "generate electrical signals across a neuronal membrane."
)

st.caption(
    "Action Potential Explorer | Interactive computational neuroscience project"
)
