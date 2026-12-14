
import streamlit as st
import matplotlib.pyplot as plt

from src.simulator import run_simulation
from src.analysis import analyse_simulation
from src.theme import apply_theme
from src.visualizations import get_plot_theme


# ---------- PAGE SETUP ----------

st.set_page_config(
    page_title="Experiment Challenges",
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



# ---------- SESSION STATE ----------

if "challenge_score" not in st.session_state:
    st.session_state.challenge_score = 0

if "challenge_attempted" not in st.session_state:
    st.session_state.challenge_attempted = False


# ---------- HEADER ----------

st.title("Experiment challenges")

st.caption(
    "Predict the outcome, test your hypothesis "
    "and understand the science behind the result."
)

st.divider()


# ---------- SCORE ----------

st.subheader("Your progress")

st.metric(
    "Challenge score",
    st.session_state.challenge_score
)

st.divider()


# ---------- CHALLENGE ----------

st.subheader("Challenge 1: Reduced sodium conductance")

st.write(
    """
    Imagine a neuron in which the maximum sodium conductance
    is reduced from its normal value.

    Sodium current plays an important role in the rising
    phase of an action potential.
    """
)

st.info(
    "Experimental conditions: Both neurons receive the same "
    "electrical stimulus. Only sodium conductance is changed."
)


# ---------- PREDICTION ----------

st.subheader("Make your prediction")

prediction = st.radio(
    "What do you think will happen to the action potential?",
    [
        "A. The peak voltage will increase.",
        "B. The peak voltage will decrease.",
        "C. The action potential will remain exactly the same.",
        "D. The peak voltage will become more positive because potassium decreases."
    ],
    index=None,
    key="challenge_prediction"
)


if st.button(
    "Check my prediction",
    use_container_width=True
):

    if prediction is None:

        st.warning("Please select an answer first.")

    elif not st.session_state.challenge_attempted:

        st.session_state.challenge_attempted = True

        if prediction.startswith("B."):

            st.session_state.challenge_score += 1
            st.session_state.challenge_correct = True

        else:

            st.session_state.challenge_correct = False

    else:

        st.info("You have already attempted this challenge.")


# ---------- FEEDBACK ----------

if st.session_state.challenge_attempted:

    if st.session_state.challenge_correct:

        st.success("Correct prediction! You earned 1 point.")

    else:

        st.error("Not quite! The correct answer is B.")

    st.divider()

    # ---------- RUN EXPERIMENT ----------

    st.subheader("Test your prediction")

    st.write(
        "Now compare a neuron with normal sodium conductance "
        "against one with reduced sodium conductance."
    )

    if st.button(
        "Run the experiment",
        use_container_width=True
    ):

        with st.spinner("Simulating both neurons..."):

            normal = run_simulation(
                I_amp=10,
                g_Na_value=120,
                g_K_value=36,
                stim_start=10,
                stim_duration=30,
                t_end=70
            )

            reduced = run_simulation(
                I_amp=10,
                g_Na_value=60,
                g_K_value=36,
                stim_start=10,
                stim_duration=30,
                t_end=70
            )

            st.session_state.challenge_normal = normal
            st.session_state.challenge_reduced = reduced

        st.success("Experiment completed!")


# ---------- EXPERIMENTAL RESULTS ----------

if "challenge_normal" in st.session_state:

    normal = st.session_state.challenge_normal
    reduced = st.session_state.challenge_reduced

    normal_analysis = analyse_simulation(normal)
    reduced_analysis = analyse_simulation(reduced)

    st.divider()

    st.subheader("Experimental results")

    col1, col2 = st.columns(2)

    with col1:

        st.caption("Normal sodium conductance")

        st.metric(
            "Peak voltage",
            f"{normal_analysis['peak_voltage']:.2f} mV"
        )

    with col2:

        st.caption("Reduced sodium conductance")

        st.metric(
            "Peak voltage",
            f"{reduced_analysis['peak_voltage']:.2f} mV"
        )


    # ---------- VOLTAGE COMPARISON ----------

    st.subheader("Action potential comparison")

    fig, ax = plt.subplots(figsize=(12, 5))

    fig.patch.set_facecolor(graph_bg)
    ax.set_facecolor(graph_bg)

    ax.plot(
        normal["time"],
        normal["voltage"],
        color=teal,
        linewidth=2,
        label="Normal sodium conductance"
    )

    ax.plot(
        reduced["time"],
        reduced["voltage"],
        color=sage,
        linewidth=2,
        label="Reduced sodium conductance"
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


    # ---------- SCIENTIFIC EXPLANATION ----------

    st.divider()

    st.subheader("Scientific explanation")

    st.write(
        """
        Sodium ions entering the neuron contribute to membrane
        depolarisation.

        Reducing maximum sodium conductance reduces the available
        sodium current for a given membrane voltage and channel state.

        This generally reduces the peak of the action potential
        under the same stimulation conditions.
        """
    )

    st.info(
        "The exact response depends on the model parameters and "
        "stimulus. Examine the graph rather than assuming that "
        "every reduced-conductance condition produces a spike."
    )


    # ---------- RESET ----------

    st.divider()

    if st.button("Reset challenge"):

        st.session_state.challenge_attempted = False

        st.session_state.pop("challenge_correct", None)
        st.session_state.pop("challenge_normal", None)
        st.session_state.pop("challenge_reduced", None)
        st.session_state.pop("challenge_prediction", None)

        st.rerun()


else:

    if not st.session_state.challenge_attempted:

        st.info(
            "Select your prediction and check your answer "
            "to unlock the experiment."
        )
