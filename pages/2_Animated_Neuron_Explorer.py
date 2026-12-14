
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from src.simulator import run_simulation
from src.theme import apply_theme
from src.visualizations import get_plot_theme


# ---------------------------------
# Page configuration
# ---------------------------------

st.set_page_config(
    page_title="Animated Neuron Explorer",
    layout="wide"
)

apply_theme()


# ---------------------------------
# Theme-aware colours: follow the selected website palette
# ---------------------------------

plot_theme = get_plot_theme()

BG = plot_theme["background"]
TEXT = plot_theme["text"]
MUTED = plot_theme["muted"]
GRID = plot_theme["border"]
TEAL = plot_theme["accent"]
SECONDARY = plot_theme["secondary"]
THIRD = plot_theme["muted"]
MEMBRANE = plot_theme["border"]


def style_axis(fig, ax):

    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    ax.tick_params(colors=MUTED)

    ax.grid(
        alpha=0.2,
        color=GRID,
        linewidth=0.7
    )

    for spine in ax.spines.values():
        spine.set_color(GRID)

    ax.xaxis.label.set_color(TEXT)
    ax.yaxis.label.set_color(TEXT)


# ---------------------------------
# Page heading
# ---------------------------------

st.title("Animated neuron explorer")

st.caption(
    "Explore how an electrical signal travels along an axon "
    "and how ion channels respond during an action potential."
)

st.divider()


# ---------------------------------
# Simulation controls
# ---------------------------------

st.subheader("Simulation controls")

col1, col2 = st.columns(2)

with col1:

    stimulus = st.slider(
        "Stimulus strength (µA/cm²)",
        0.0,
        20.0,
        10.0,
        0.5
    )

with col2:

    speed = st.slider(
        "Animation playback speed",
        1,
        10,
        5
    )

# Speed now controls how many milliseconds are advanced
# each time the user moves to the next frame.
playback_step = speed * 0.1

if st.button(
    "Generate neuron simulation",
    use_container_width=True
):

    with st.spinner("Generating neuronal activity..."):

        results = run_simulation(
            I_amp=stimulus,
            g_Na_value=120,
            g_K_value=36,
            stim_start=10,
            stim_duration=30,
            t_end=60
        )

        st.session_state["neuron_results"] = results
        st.session_state["neuron_playback_step"] = playback_step

    st.success("Simulation generated successfully!")


# ---------------------------------
# Neuron visualisation
# ---------------------------------

if "neuron_results" in st.session_state:

    results = st.session_state["neuron_results"]

    time = results["time"]
    voltage = results["voltage"]

    st.divider()

    st.subheader("Axon activity")

    st.caption(
        "Move the time slider to examine different stages "
        "of the simulated action potential."
    )

    # ---------------------------------
    # Time selection
    # ---------------------------------

    frame = st.slider(
        "Simulation time (ms)",
        min_value=0.0,
        max_value=float(time[-1]),
        value=0.0,
        step=float(
            st.session_state.get("neuron_playback_step", 0.5)
        )
    )

    index = np.argmin(np.abs(time - frame))

    current_voltage = voltage[index]

    # ---------------------------------
    # Determine electrical state
    # ---------------------------------

    if current_voltage > 0:

        state = "Depolarization"
        state_color = TEAL
        explanation = (
            "The membrane potential is positive. "
            "The neuron is in the depolarized part "
            "of the action potential."
        )

    elif current_voltage > -55:

        state = "Rising phase"
        state_color = THIRD
        explanation = (
            "The membrane potential is rising from "
            "its resting level."
        )

    elif current_voltage < -70:

        state = "Hyperpolarization"
        state_color = SECONDARY
        explanation = (
            "The membrane potential is below its "
            "usual resting level."
        )

    else:

        state = "Resting / recovery"
        state_color = MUTED
        explanation = (
            "The membrane is near its resting range "
            "or returning towards it."
        )


    # ---------------------------------
    # Axon illustration and state
    # ---------------------------------

    col1, col2 = st.columns([2, 1])

    with col1:

        fig, ax = plt.subplots(figsize=(11, 4))

        fig.patch.set_facecolor(BG)
        ax.set_facecolor(BG)

        # Axon body
        ax.plot(
            [0.5, 9.5],
            [2, 2],
            color=TEAL,
            linewidth=20,
            alpha=0.12,
            solid_capstyle="round"
        )

        ax.plot(
            [0.5, 9.5],
            [2, 2],
            color=TEAL,
            linewidth=2,
            alpha=0.9
        )

        # Myelin-like segments
        for x in [1, 2.5, 4, 5.5, 7, 8.5]:

            segment = FancyBboxPatch(
                (x, 1.55),
                0.8,
                0.9,
                boxstyle="round,pad=0.05",
                facecolor=MEMBRANE,
                edgecolor=TEAL,
                linewidth=1.3,
                alpha=0.9
            )

            ax.add_patch(segment)

        # Position of the selected signal
        active_x = 0.5 + 9 * index / (len(time) - 1)

        ax.scatter(
            active_x,
            2,
            s=300,
            color=state_color,
            edgecolors=TEXT,
            linewidths=1.5,
            zorder=5
        )

        ax.text(
            active_x,
            2.8,
            "Signal",
            color=TEXT,
            ha="center",
            fontsize=10
        )

        ax.text(
            5,
            0.8,
            "AXON — SCHEMATIC",
            color=TEXT,
            ha="center",
            fontsize=12,
            weight="bold"
        )

        ax.set_xlim(0, 10)
        ax.set_ylim(0, 3.5)
        ax.axis("off")

        st.pyplot(fig, use_container_width=True)
        plt.close(fig)


    with col2:

        st.markdown("#### Current state")

        st.markdown(
            f"<h3 style='color:{state_color};'>{state}</h3>",
            unsafe_allow_html=True
        )

        st.metric(
            "Membrane voltage",
            f"{current_voltage:.2f} mV"
        )

        st.metric(
            "Simulation time",
            f"{time[index]:.2f} ms"
        )

        st.caption(explanation)


    # ---------------------------------
    # Action potential timeline
    # ---------------------------------

    st.divider()

    st.subheader("Action potential timeline")

    fig2, ax2 = plt.subplots(figsize=(12, 3.5))

    ax2.plot(
        time,
        voltage,
        color=TEAL,
        linewidth=2
    )

    ax2.axvline(
        time[index],
        color=THIRD,
        linestyle="--",
        linewidth=1.5,
        label="Selected time"
    )

    ax2.scatter(
        time[index],
        voltage[index],
        color=THIRD,
        s=45,
        zorder=5
    )

    ax2.set_xlabel("Time (ms)")
    ax2.set_ylabel("Voltage (mV)")

    style_axis(fig2, ax2)

    ax2.legend(
        facecolor=BG,
        labelcolor=TEXT
    )

    st.pyplot(fig2, use_container_width=True)
    plt.close(fig2)


    # ---------------------------------
    # Ion channel activity
    # ---------------------------------

    st.divider()

    st.subheader("Ion channel activity")

    st.caption(
        "Examine the sodium and potassium channel variables "
        "at the selected simulation time."
    )

    m_value = results["m"][index]
    h_value = results["h"][index]
    n_value = results["n"][index]

    sodium_opening = results["P_Na"][index]
    potassium_opening = results["P_K"][index]

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("#### Sodium channel")

        st.metric(
            "Effective opening fraction",
            f"{sodium_opening:.4f}"
        )

        st.metric(
            "Activation (m)",
            f"{m_value:.3f}"
        )

        st.metric(
            "Inactivation (h)",
            f"{h_value:.3f}"
        )

    with col2:

        st.markdown("#### Potassium channel")

        st.metric(
            "Effective opening fraction",
            f"{potassium_opening:.4f}"
        )

        st.metric(
            "Activation (n)",
            f"{n_value:.3f}"
        )


    # ---------------------------------
    # Membrane cross-section
    # ---------------------------------

    st.markdown("#### Membrane cross-section")

    fig3, ax3 = plt.subplots(figsize=(11, 5))

    fig3.patch.set_facecolor(BG)
    ax3.set_facecolor(BG)

    # Membrane layers
    ax3.fill_between(
        [0, 10],
        2.0,
        2.8,
        color=MEMBRANE,
        alpha=0.9
    )

    ax3.fill_between(
        [0, 10],
        1.2,
        2.0,
        color=MEMBRANE,
        alpha=0.9
    )

    # Space labels
    ax3.text(
        5,
        3.5,
        "EXTRACELLULAR SPACE",
        color=TEXT,
        ha="center",
        fontsize=12
    )

    ax3.text(
        5,
        0.5,
        "INTRACELLULAR SPACE",
        color=TEXT,
        ha="center",
        fontsize=12
    )

    # Sodium channel
    na_channel = FancyBboxPatch(
        (2, 1.4),
        1.0,
        1.2,
        boxstyle="round,pad=0.08",
        facecolor=TEAL,
        edgecolor=TEXT,
        linewidth=1.5
    )

    # Potassium channel
    k_channel = FancyBboxPatch(
        (7, 1.4),
        1.0,
        1.2,
        boxstyle="round,pad=0.08",
        facecolor=SECONDARY,
        edgecolor=TEXT,
        linewidth=1.5
    )

    ax3.add_patch(na_channel)
    ax3.add_patch(k_channel)

    ax3.text(
        2.5,
        2.95,
        "Na⁺ channel",
        color=TEAL,
        ha="center",
        fontsize=11
    )

    ax3.text(
        7.5,
        2.95,
        "K⁺ channel",
        color=SECONDARY,
        ha="center",
        fontsize=11
    )

    # Sodium movement
    if sodium_opening > 0.01:

        ax3.add_patch(
            FancyArrowPatch(
                (2.5, 3.1),
                (2.5, 0.9),
                arrowstyle="-|>",
                mutation_scale=20,
                color=TEAL,
                linewidth=2.5
            )
        )

        ax3.text(
            1.0,
            1.0,
            "Na⁺ IN",
            color=TEAL,
            fontsize=10
        )

    # Potassium movement
    if potassium_opening > 0.01:

        ax3.add_patch(
            FancyArrowPatch(
                (7.5, 0.9),
                (7.5, 3.1),
                arrowstyle="-|>",
                mutation_scale=20,
                color=SECONDARY,
                linewidth=2.5
            )
        )

        ax3.text(
            8.3,
            1.0,
            "K⁺ OUT",
            color=SECONDARY,
            fontsize=10
        )

    ax3.set_xlim(0, 10)
    ax3.set_ylim(0, 4)
    ax3.axis("off")

    st.pyplot(fig3, use_container_width=True)
    plt.close(fig3)


else:

    st.info(
        "Generate a simulation to explore axon activity "
        "and ion channel behaviour."
    )
