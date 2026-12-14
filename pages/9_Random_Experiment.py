
import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
import random

from src.simulator import run_simulation
from src.analysis import analyse_simulation
from src.theme import apply_theme
from src.visualizations import get_plot_theme


# ---------- PAGE SETUP ----------

st.set_page_config(
    page_title="Random Experiment Generator",
    layout="wide"
)

apply_theme()


# ---------- GRAPH THEME: SELECTED WEBSITE PALETTE ----------

plot_theme = get_plot_theme()

graph_bg = plot_theme["background"]
text_color = plot_theme["text"]
muted_color = plot_theme["muted"]
grid_color = plot_theme["border"]
teal = plot_theme["accent"]
sage = plot_theme["secondary"]
neutral = plot_theme["muted"]



# ---------- HEADER ----------

st.title("Random experiment generator")

st.caption(
    "Discover how different neuronal conditions influence "
    "action potential generation."
)

st.divider()


# ---------- GENERATE CONDITIONS ----------

st.subheader("Generate experimental conditions")

st.write(
    """
    Generate a random combination of stimulus strength,
    stimulus duration and ion channel conductances.
    """
)

if st.button(
    "Generate random experiment",
    use_container_width=True
):

    experiment = {
        "stimulus": round(random.uniform(2.0, 20.0), 1),
        "duration": random.randint(5, 35),
        "sodium": random.choice([40, 60, 80, 100, 120, 140, 160]),
        "potassium": random.choice([15, 20, 25, 30, 36, 45, 55, 65])
    }

    st.session_state.random_experiment = experiment

    st.session_state.pop("random_results", None)
    st.session_state.pop("random_analysis", None)


# ---------- DISPLAY GENERATED CONDITIONS ----------

if "random_experiment" in st.session_state:

    experiment = st.session_state.random_experiment

    st.divider()

    st.subheader("Generated conditions")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Stimulus strength",
            f"{experiment['stimulus']} µA/cm²"
        )

    with col2:

        st.metric(
            "Stimulus duration",
            f"{experiment['duration']} ms"
        )

    with col3:

        st.metric(
            "Sodium conductance",
            experiment["sodium"]
        )

    with col4:

        st.metric(
            "Potassium conductance",
            experiment["potassium"]
        )


    # ---------- RUN SIMULATION ----------

    st.divider()

    st.subheader("Run the experiment")

    if st.button(
        "Run simulation",
        use_container_width=True
    ):

        with st.spinner("Simulating neuronal activity..."):

            results = run_simulation(
                I_amp=experiment["stimulus"],
                g_Na_value=experiment["sodium"],
                g_K_value=experiment["potassium"],
                stim_start=10,
                stim_duration=experiment["duration"],
                t_end=70
            )

            analysis = analyse_simulation(results)

            st.session_state.random_results = results
            st.session_state.random_analysis = analysis

        st.success("Random experiment completed!")


# ---------- EXPERIMENTAL RESULTS ----------

if "random_results" in st.session_state:

    results = st.session_state.random_results
    analysis = st.session_state.random_analysis

    st.divider()

    st.subheader("Experimental results")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Peak voltage",
            f"{analysis['peak_voltage']:.2f} mV"
        )

    with col2:

        st.metric(
            "Detected spike count",
            analysis["spike_count"]
        )

    with col3:

        st.metric(
            "Resting voltage",
            f"{analysis['resting_voltage']:.2f} mV"
        )


    # ---------- MEMBRANE POTENTIAL GRAPH ----------

    st.divider()

    st.subheader("Action potential")

    fig, ax = plt.subplots(figsize=(12, 5))

    fig.patch.set_facecolor(graph_bg)
    ax.set_facecolor(graph_bg)

    ax.plot(
        results["time"],
        results["voltage"],
        color=teal,
        linewidth=2,
        label="Membrane potential"
    )

    ax.axhline(
        -65,
        color=muted_color,
        linestyle="--",
        alpha=0.7,
        label="Resting potential"
    )

    ax.set_xlabel("Time (ms)", color=text_color)
    ax.set_ylabel("Membrane potential (mV)", color=text_color)

    ax.tick_params(colors=muted_color)

    ax.grid(
        True,
        color=grid_color,
        alpha=0.25,
        linewidth=0.7
    )

    legend = ax.legend(
        facecolor=graph_bg,
        edgecolor=grid_color
    )

    for label in legend.get_texts():
        label.set_color(text_color)

    for spine in ax.spines.values():
        spine.set_color(grid_color)

    fig.tight_layout()

    st.pyplot(fig, use_container_width=True)

    plt.close(fig)


    # ---------- IONIC CURRENT GRAPH ----------

    st.divider()

    st.subheader("Ionic current analysis")

    fig, ax = plt.subplots(figsize=(12, 5))

    fig.patch.set_facecolor(graph_bg)
    ax.set_facecolor(graph_bg)

    ax.plot(
        results["time"],
        results["I_Na"],
        color=teal,
        linewidth=1.8,
        label="Sodium current"
    )

    ax.plot(
        results["time"],
        results["I_K"],
        color=sage,
        linewidth=1.8,
        label="Potassium current"
    )

    ax.plot(
        results["time"],
        results["I_L"],
        color=neutral,
        linewidth=1.8,
        label="Leak current"
    )

    ax.set_xlabel("Time (ms)", color=text_color)
    ax.set_ylabel("Current (µA/cm²)", color=text_color)

    ax.tick_params(colors=muted_color)

    ax.grid(
        True,
        color=grid_color,
        alpha=0.25,
        linewidth=0.7
    )

    legend = ax.legend(
        facecolor=graph_bg,
        edgecolor=grid_color
    )

    for label in legend.get_texts():
        label.set_color(text_color)

    for spine in ax.spines.values():
        spine.set_color(grid_color)

    fig.tight_layout()

    st.pyplot(fig, use_container_width=True)

    plt.close(fig)


    # ---------- EXPERIMENTAL INTERPRETATION ----------

    st.divider()

    st.subheader("Experimental interpretation")

    if analysis["spike_count"] > 0:

        st.success(
            "The simulation produced at least one detected "
            "action potential."
        )

    else:

        st.warning(
            "No positive action potential peak was detected "
            "under these conditions."
        )

    st.write(
        """
        Examine how the randomly selected stimulus and conductances
        influenced the membrane voltage and ionic currents.

        Compare the peak voltage and current traces to understand
        how changing neuronal conditions affects the response.
        """
    )


    # ---------- CSV DOWNLOAD ----------

    st.divider()

    st.subheader("Export experimental data")

    experimental_data = pd.DataFrame({
        "Time (ms)": results["time"],
        "Voltage (mV)": results["voltage"],
        "Sodium current": results["I_Na"],
        "Potassium current": results["I_K"],
        "Leak current": results["I_L"]
    })

    st.download_button(
        "Download experimental data (CSV)",
        data=experimental_data.to_csv(index=False),
        file_name="random_neuron_experiment.csv",
        mime="text/csv",
        use_container_width=True
    )
