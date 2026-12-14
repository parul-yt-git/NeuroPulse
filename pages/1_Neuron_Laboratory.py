
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

from src.simulator import run_simulation
from src.analysis import analyse_simulation
from src.theme import apply_theme
from src.visualizations import get_plot_theme


# ---------------------------------
# Page configuration
# ---------------------------------

st.set_page_config(
    page_title="Neuron Laboratory",
    layout="wide"
)

apply_theme()


# ---------------------------------
# Graph styling: follow the selected website palette
# ---------------------------------

plot_theme = get_plot_theme()

FIGURE_BG = plot_theme["background"]
AXIS_BG = plot_theme["background"]
TEXT_COLOR = plot_theme["text"]
MUTED_COLOR = plot_theme["muted"]
GRID_COLOR = plot_theme["border"]
ACCENT = plot_theme["accent"]
SECONDARY = plot_theme["secondary"]
THIRD = plot_theme["muted"]
STIMULUS_COLOR = plot_theme["highlight"]


def style_axis(fig, ax, xlabel, ylabel):

    fig.patch.set_facecolor(FIGURE_BG)
    ax.set_facecolor(AXIS_BG)

    ax.set_xlabel(xlabel, color=TEXT_COLOR)
    ax.set_ylabel(ylabel, color=TEXT_COLOR)

    ax.tick_params(colors=MUTED_COLOR)

    ax.grid(
        alpha=0.22,
        color=GRID_COLOR,
        linewidth=0.7
    )

    for spine in ax.spines.values():
        spine.set_color(GRID_COLOR)

    ax.title.set_color(TEXT_COLOR)


# ---------------------------------
# Page heading
# ---------------------------------

st.title("Neuron laboratory")

st.caption(
    "Investigate how electrical stimulation and "
    "ion channel conductance influence neuronal activity."
)

st.divider()


# ---------------------------------
# Experimental controls
# ---------------------------------

st.subheader("Experimental controls")

col1, col2 = st.columns(2)

with col1:

    I_amp = st.slider(
        "Stimulus strength (µA/cm²)",
        min_value=0.0,
        max_value=20.0,
        value=10.0,
        step=0.5
    )

    stim_duration = st.slider(
        "Stimulus duration (ms)",
        min_value=1.0,
        max_value=40.0,
        value=30.0,
        step=1.0
    )

    stim_start = st.slider(
        "Stimulus start time (ms)",
        min_value=1.0,
        max_value=20.0,
        value=10.0,
        step=1.0
    )

with col2:

    g_Na_value = st.slider(
        "Sodium conductance (mS/cm²)",
        min_value=30.0,
        max_value=180.0,
        value=120.0,
        step=5.0
    )

    g_K_value = st.slider(
        "Potassium conductance (mS/cm²)",
        min_value=10.0,
        max_value=70.0,
        value=36.0,
        step=2.0
    )

    t_end = st.slider(
        "Total simulation time (ms)",
        min_value=40.0,
        max_value=100.0,
        value=60.0,
        step=5.0
    )


st.divider()


# ---------------------------------
# Run simulation
# ---------------------------------

if st.button(
    "Run simulation",
    use_container_width=True
):

    if stim_start + stim_duration >= t_end:

        st.warning(
            "Please leave some time after the stimulus ends."
        )

    else:

        with st.spinner("Simulating neuronal activity..."):

            results = run_simulation(
                I_amp=I_amp,
                g_Na_value=g_Na_value,
                g_K_value=g_K_value,
                stim_start=stim_start,
                stim_duration=stim_duration,
                t_end=t_end
            )

            measurements = analyse_simulation(results)

            st.session_state["results"] = results
            st.session_state["measurements"] = measurements

            # Save the parameters used for this simulation.
            st.session_state["simulation_parameters"] = {
                "stim_start": stim_start,
                "stim_duration": stim_duration
            }


# ---------------------------------
# Display simulation results
# ---------------------------------

if "results" in st.session_state:

    results = st.session_state["results"]
    measurements = st.session_state["measurements"]

    saved_parameters = st.session_state.get(
        "simulation_parameters",
        {
            "stim_start": stim_start,
            "stim_duration": stim_duration
        }
    )

    plot_stim_start = saved_parameters["stim_start"]

    plot_stim_duration = saved_parameters["stim_duration"]


    st.subheader("Simulation results")


    # ---------------------------------
    # Measurements
    # ---------------------------------

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Peak voltage",
        f"{measurements['peak_voltage']:.2f} mV"
    )

    c2.metric(
        "Spike count",
        measurements["spike_count"]
    )

    c3.metric(
        "Resting voltage",
        f"{measurements['resting_voltage']:.2f} mV"
    )


    st.divider()


    # ---------------------------------
    # 1. Membrane potential
    # ---------------------------------

    st.markdown("#### Membrane potential")

    fig, ax = plt.subplots(figsize=(12, 4))

    ax.plot(
        results["time"],
        results["voltage"],
        color=ACCENT,
        linewidth=2.2,
        label="Membrane voltage"
    )

    ax.axhline(
        -65,
        color=MUTED_COLOR,
        linestyle="--",
        alpha=0.65,
        label="Reference resting potential"
    )

    ax.axvspan(
        plot_stim_start,
        plot_stim_start + plot_stim_duration,
        color=STIMULUS_COLOR,
        alpha=0.10,
        label="Stimulus"
    )

    style_axis(
        fig,
        ax,
        "Time (ms)",
        "Voltage (mV)"
    )

    ax.legend(
        facecolor=AXIS_BG,
        labelcolor=TEXT_COLOR,
        framealpha=0.8
    )

    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


    # ---------------------------------
    # 2. Ionic currents
    # ---------------------------------

    st.markdown("#### Ionic currents")

    fig2, ax2 = plt.subplots(figsize=(12, 4))

    ax2.plot(
        results["time"],
        results["I_Na"],
        color=ACCENT,
        linewidth=1.8,
        label="Sodium"
    )

    ax2.plot(
        results["time"],
        results["I_K"],
        color=SECONDARY,
        linewidth=1.8,
        label="Potassium"
    )

    ax2.plot(
        results["time"],
        results["I_L"],
        color=THIRD,
        linewidth=1.8,
        label="Leak"
    )

    style_axis(
        fig2,
        ax2,
        "Time (ms)",
        "Current (µA/cm²)"
    )

    ax2.legend(
        facecolor=AXIS_BG,
        labelcolor=TEXT_COLOR
    )

    st.pyplot(fig2, use_container_width=True)
    plt.close(fig2)


    # ---------------------------------
    # 3. Gating variables
    # ---------------------------------

    st.markdown("#### Ion channel gating variables")

    fig3, ax3 = plt.subplots(figsize=(12, 4))

    ax3.plot(
        results["time"],
        results["m"],
        color=ACCENT,
        linewidth=1.8,
        label="m — Sodium activation"
    )

    ax3.plot(
        results["time"],
        results["h"],
        color=THIRD,
        linewidth=1.8,
        label="h — Sodium inactivation"
    )

    ax3.plot(
        results["time"],
        results["n"],
        color=SECONDARY,
        linewidth=1.8,
        label="n — Potassium activation"
    )

    ax3.set_ylim(0, 1)

    style_axis(
        fig3,
        ax3,
        "Time (ms)",
        "Gating variable value"
    )

    ax3.legend(
        facecolor=AXIS_BG,
        labelcolor=TEXT_COLOR
    )

    st.pyplot(fig3, use_container_width=True)
    plt.close(fig3)


    # ---------------------------------
    # 4. Effective channel opening fractions
    # ---------------------------------

    st.markdown("#### Effective channel opening fractions")

    fig4, ax4 = plt.subplots(figsize=(12, 4))

    ax4.plot(
        results["time"],
        results["P_Na"],
        color=ACCENT,
        linewidth=1.8,
        label="Sodium: m³h"
    )

    ax4.plot(
        results["time"],
        results["P_K"],
        color=SECONDARY,
        linewidth=1.8,
        label="Potassium: n⁴"
    )

    ax4.set_ylim(0, 1)

    style_axis(
        fig4,
        ax4,
        "Time (ms)",
        "Effective opening fraction"
    )

    ax4.legend(
        facecolor=AXIS_BG,
        labelcolor=TEXT_COLOR
    )

    st.pyplot(fig4, use_container_width=True)
    plt.close(fig4)


    # ---------------------------------
    # 5. External stimulus
    # ---------------------------------

    st.markdown("#### Applied external stimulus")

    fig5, ax5 = plt.subplots(figsize=(12, 3))

    ax5.plot(
        results["time"],
        results["I_ext"],
        color=ACCENT,
        linewidth=2
    )

    style_axis(
        fig5,
        ax5,
        "Time (ms)",
        "Current (µA/cm²)"
    )

    st.pyplot(fig5, use_container_width=True)
    plt.close(fig5)


    # ---------------------------------
    # Export experiment data
    # ---------------------------------

    st.divider()

    st.subheader("Export your experiment")

    experiment_data = pd.DataFrame({

        "Time_ms": results["time"],

        "Voltage_mV": results["voltage"],

        "Sodium_activation_m": results["m"],

        "Sodium_inactivation_h": results["h"],

        "Potassium_activation_n": results["n"],

        "Sodium_current": results["I_Na"],

        "Potassium_current": results["I_K"],

        "Leak_current": results["I_L"],

        "External_current": results["I_ext"],

        "Sodium_opening_fraction": results["P_Na"],

        "Potassium_opening_fraction": results["P_K"]

    })

    csv_data = experiment_data.to_csv(index=False)

    st.download_button(
        label="Download experiment data (CSV)",
        data=csv_data,
        file_name="action_potential_experiment.csv",
        mime="text/csv"
    )

    st.success("Simulation completed successfully!")


else:

    st.info(
        "Adjust the experimental controls and run a simulation "
        "to explore neuronal activity."
    )
