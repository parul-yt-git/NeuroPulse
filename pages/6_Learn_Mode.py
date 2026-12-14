
import streamlit as st
import matplotlib.pyplot as plt

from src.simulator import run_simulation
from src.theme import apply_theme
from src.visualizations import get_plot_theme


# ---------- PAGE SETUP ----------

st.set_page_config(
    page_title="Learn Action Potential",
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
highlight_color = plot_theme["highlight"]



# ---------- HEADER ----------

st.title("Learn mode")

st.caption(
    "Explore the five stages of an action potential "
    "through explanations and an interactive voltage graph."
)

st.divider()


# ---------- REFERENCE SIMULATION ----------

if "learning_results" not in st.session_state:

    st.session_state.learning_results = run_simulation(
        I_amp=10,
        g_Na_value=120,
        g_K_value=36,
        stim_start=10,
        stim_duration=30,
        t_end=60
    )

results = st.session_state.learning_results


# ---------- LEARNING STAGES ----------

stages = [

    {
        "name": "1. Resting potential",
        "range": (0, 9),

        "explanation": """
At rest, the neuron has a membrane potential of approximately
-65 mV in this model.

The inside of the neuron is negative relative to the outside.

Voltage-gated sodium and potassium channels are mostly closed,
although potassium leak channels contribute to the resting state.
""",

        "event": "The neuron is maintaining its resting membrane potential."
    },

    {
        "name": "2. Depolarisation",
        "range": (10, 15),

        "explanation": """
When the stimulus is strong enough, voltage-gated sodium
channels open.

Sodium ions enter the neuron, making the inside less negative.

The membrane potential rises rapidly.
""",

        "event": "Sodium conductance increases and the membrane depolarises."
    },

    {
        "name": "3. Peak of action potential",
        "range": (15, 22),

        "explanation": """
The membrane reaches a positive voltage.

Sodium channels begin to inactivate, while potassium
conductance continues to increase.

The inward sodium current becomes less dominant.
""",

        "event": "The membrane reaches its peak voltage."
    },

    {
        "name": "4. Repolarisation",
        "range": (22, 35),

        "explanation": """
Sodium channels are inactivated.

Potassium ions move out of the neuron through open
voltage-gated potassium channels.

The membrane potential becomes negative again.
""",

        "event": "The membrane potential returns towards its resting value."
    },

    {
        "name": "5. Hyperpolarisation",
        "range": (35, 50),

        "explanation": """
Potassium channels close gradually.

Potassium conductance remains elevated briefly,
allowing the membrane potential to fall below its
resting value.

The membrane then moves back towards its resting state.
""",

        "event": "The membrane briefly becomes more negative than its resting potential."
    }

]


# ---------- NAVIGATION STATE ----------

if "learning_stage" not in st.session_state:
    st.session_state.learning_stage = 0

current_stage = st.session_state.learning_stage


# ---------- LEARNING PROGRESS ----------

st.subheader("Your learning journey")

st.progress(
    (current_stage + 1) / len(stages)
)

st.caption(
    f"Stage {current_stage + 1} of {len(stages)}"
)


# ---------- STAGE SELECTION ----------

stage_names = [
    stage["name"] for stage in stages
]

selected_stage = st.selectbox(
    "Choose a stage to explore",
    options=range(len(stages)),
    format_func=lambda x: stage_names[x],
    index=current_stage
)

st.session_state.learning_stage = selected_stage

current_stage = selected_stage
stage = stages[current_stage]


# ---------- STAGE EXPLANATION ----------

st.divider()

st.subheader(stage["name"])

st.write(stage["explanation"])

st.info(stage["event"])


# ---------- VOLTAGE GRAPH ----------

start_time, end_time = stage["range"]

time = results["time"]
voltage = results["voltage"]

fig, ax = plt.subplots(figsize=(12, 5))

fig.patch.set_facecolor(graph_bg)
ax.set_facecolor(graph_bg)

ax.plot(
    time,
    voltage,
    color=teal,
    linewidth=2,
    label="Membrane potential"
)

ax.axvspan(
    start_time,
    end_time,
    color=highlight_color,
    alpha=0.18,
    label="Selected stage"
)

ax.axhline(
    -65,
    color=muted_color,
    linestyle="--",
    alpha=0.7,
    linewidth=1,
    label="Resting potential"
)

ax.set_title(
    "Action potential — selected stage",
    color=text_color
)

ax.set_xlabel(
    "Time (ms)",
    color=text_color
)

ax.set_ylabel(
    "Membrane potential (mV)",
    color=text_color
)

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


# ---------- STAGE NAVIGATION ----------

st.divider()

previous_col, next_col = st.columns(2)

with previous_col:

    if st.button(
        "Previous stage",
        disabled=current_stage == 0,
        use_container_width=True
    ):

        st.session_state.learning_stage = current_stage - 1
        st.rerun()


with next_col:

    if st.button(
        "Next stage",
        disabled=current_stage == len(stages) - 1,
        use_container_width=True
    ):

        st.session_state.learning_stage = current_stage + 1
        st.rerun()


# ---------- COMPLETION ----------

if current_stage == len(stages) - 1:

    st.success(
        "You have completed all five stages of the action potential!"
    )
