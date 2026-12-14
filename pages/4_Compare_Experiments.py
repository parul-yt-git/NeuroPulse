
import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd

from src.simulator import run_simulation
from src.analysis import analyse_simulation
from src.theme import apply_theme
from src.visualizations import get_plot_theme


# ---------- PAGE SETUP ----------

st.set_page_config(
    page_title="Compare Experiments",
    layout="wide"
)

apply_theme()


# ---------- THEME-AWARE GRAPH STYLE ----------

plot_theme = get_plot_theme()

graph_bg = plot_theme["background"]
text_color = plot_theme["text"]
muted_color = plot_theme["muted"]
grid_color = plot_theme["border"]
teal = plot_theme["accent"]
sage = plot_theme["secondary"]
neutral = plot_theme["muted"]



def style_graph(fig, axes):
    fig.patch.set_facecolor(graph_bg)

    for ax in axes:
        ax.set_facecolor(graph_bg)
        ax.tick_params(colors=muted_color)

        ax.xaxis.label.set_color(text_color)
        ax.yaxis.label.set_color(text_color)
        ax.title.set_color(text_color)

        ax.grid(
            True,
            color=grid_color,
            alpha=0.25,
            linewidth=0.7
        )

        for spine in ax.spines.values():
            spine.set_color(grid_color)


def style_legend(ax):
    legend = ax.legend(
        facecolor=graph_bg,
        edgecolor=grid_color
    )

    if legend:
        for label in legend.get_texts():
            label.set_color(text_color)


# ---------- HEADER ----------

st.title("Compare experiments")

st.caption(
    "Compare two Hodgkin–Huxley simulations "
    "to examine how changes in ion conductance affect neuronal activity."
)

st.divider()


# ---------- EXPERIMENT CONDITIONS ----------

st.subheader("Experimental conditions")

st.write(
    "Both experiments receive the same electrical stimulus. "
    "Change sodium and potassium conductance independently "
    "to compare their effects."
)

col1, col2 = st.columns(2)

with col1:

    st.markdown("### Experiment A")
    st.caption("Reference experiment")

    gna_a = st.slider(
        "Sodium conductance — A",
        min_value=20.0,
        max_value=180.0,
        value=120.0,
        step=5.0
    )

    gk_a = st.slider(
        "Potassium conductance — A",
        min_value=10.0,
        max_value=80.0,
        value=36.0,
        step=2.0
    )


with col2:

    st.markdown("### Experiment B")
    st.caption("Modified experiment")

    gna_b = st.slider(
        "Sodium conductance — B",
        min_value=20.0,
        max_value=180.0,
        value=60.0,
        step=5.0
    )

    gk_b = st.slider(
        "Potassium conductance — B",
        min_value=10.0,
        max_value=80.0,
        value=36.0,
        step=2.0
    )


# ---------- COMMON STIMULUS ----------

st.divider()

st.subheader("Common electrical stimulus")

col3, col4, col5 = st.columns(3)

with col3:

    stimulus = st.slider(
        "Stimulus strength",
        min_value=0.0,
        max_value=20.0,
        value=10.0,
        step=0.5
    )

with col4:

    duration = st.slider(
        "Stimulus duration (ms)",
        min_value=1.0,
        max_value=40.0,
        value=30.0,
        step=1.0
    )

with col5:

    simulation_time = st.slider(
        "Total simulation time (ms)",
        min_value=40.0,
        max_value=120.0,
        value=70.0,
        step=5.0
    )


# ---------- RUN COMPARISON ----------

st.divider()

if st.button(
    "Run comparison",
    use_container_width=True
):

    with st.spinner("Running both experiments..."):

        results_a = run_simulation(
            I_amp=stimulus,
            g_Na_value=gna_a,
            g_K_value=gk_a,
            stim_start=10.0,
            stim_duration=duration,
            t_end=simulation_time
        )

        results_b = run_simulation(
            I_amp=stimulus,
            g_Na_value=gna_b,
            g_K_value=gk_b,
            stim_start=10.0,
            stim_duration=duration,
            t_end=simulation_time
        )

        analysis_a = analyse_simulation(results_a)
        analysis_b = analyse_simulation(results_b)

        st.session_state["comparison_a"] = results_a
        st.session_state["comparison_b"] = results_b

        st.session_state["comparison_analysis_a"] = analysis_a
        st.session_state["comparison_analysis_b"] = analysis_b

    st.success("Both experiments completed successfully!")


# ---------- DISPLAY COMPARISON ----------

if "comparison_a" in st.session_state:

    results_a = st.session_state["comparison_a"]
    results_b = st.session_state["comparison_b"]

    analysis_a = st.session_state["comparison_analysis_a"]
    analysis_b = st.session_state["comparison_analysis_b"]


    # ---------- NUMERICAL COMPARISON ----------

    st.divider()

    st.subheader("Numerical comparison")

    metric1, metric2, metric3 = st.columns(3)

    with metric1:

        st.metric(
            "Peak voltage — A",
            f"{analysis_a['peak_voltage']:.2f} mV"
        )

        st.metric(
            "Peak voltage — B",
            f"{analysis_b['peak_voltage']:.2f} mV"
        )

    with metric2:

        st.metric(
            "Spike count — A",
            analysis_a["spike_count"]
        )

        st.metric(
            "Spike count — B",
            analysis_b["spike_count"]
        )

    with metric3:

        difference = (
            analysis_b["peak_voltage"]
            - analysis_a["peak_voltage"]
        )

        st.metric(
            "Peak voltage difference (B − A)",
            f"{difference:.2f} mV"
        )


    # ---------- GRAPHICAL COMPARISON ----------

    st.divider()

    st.subheader("Graphical comparison")

    st.caption(
        "The two experiments are shown together "
        "to make differences in their electrical responses easier to identify."
    )

    tab1, tab2, tab3 = st.tabs([
        "Voltage comparison",
        "Ionic currents",
        "Gating variables"
    ])


    # ---------- VOLTAGE COMPARISON ----------

    with tab1:

        fig, ax = plt.subplots(figsize=(12, 5))

        style_graph(fig, [ax])

        ax.plot(
            results_a["time"],
            results_a["voltage"],
            color=teal,
            linewidth=2,
            label="Experiment A"
        )

        ax.plot(
            results_b["time"],
            results_b["voltage"],
            color=sage,
            linewidth=2,
            label="Experiment B"
        )

        ax.axhline(
            -65,
            color=neutral,
            linestyle="--",
            alpha=0.8,
            label="Resting potential"
        )

        ax.set_title("Membrane potential comparison")
        ax.set_xlabel("Time (ms)")
        ax.set_ylabel("Voltage (mV)")

        style_legend(ax)

        fig.tight_layout()

        st.pyplot(fig, use_container_width=True)
        plt.close(fig)


    # ---------- IONIC CURRENT COMPARISON ----------

    with tab2:

        fig, axes = plt.subplots(2, 1, figsize=(12, 7))

        style_graph(fig, axes)

        axes[0].plot(
            results_a["time"],
            results_a["I_Na"],
            color=teal,
            linewidth=1.8,
            label="Experiment A"
        )

        axes[0].plot(
            results_b["time"],
            results_b["I_Na"],
            color=sage,
            linewidth=1.8,
            label="Experiment B"
        )

        axes[0].set_title("Sodium current")
        axes[0].set_ylabel("Current (µA/cm²)")

        style_legend(axes[0])


        axes[1].plot(
            results_a["time"],
            results_a["I_K"],
            color=teal,
            linewidth=1.8,
            label="Experiment A"
        )

        axes[1].plot(
            results_b["time"],
            results_b["I_K"],
            color=sage,
            linewidth=1.8,
            label="Experiment B"
        )

        axes[1].set_title("Potassium current")
        axes[1].set_xlabel("Time (ms)")
        axes[1].set_ylabel("Current (µA/cm²)")

        style_legend(axes[1])

        fig.tight_layout()

        st.pyplot(fig, use_container_width=True)
        plt.close(fig)


    # ---------- GATING VARIABLES ----------

    with tab3:

        fig, axes = plt.subplots(3, 1, figsize=(12, 9))

        style_graph(fig, axes)

        variables = [
            ("m", "Sodium activation (m)"),
            ("h", "Sodium inactivation (h)"),
            ("n", "Potassium activation (n)")
        ]

        for ax, (variable, title) in zip(axes, variables):

            ax.plot(
                results_a["time"],
                results_a[variable],
                color=teal,
                linewidth=1.8,
                label="Experiment A"
            )

            ax.plot(
                results_b["time"],
                results_b[variable],
                color=sage,
                linewidth=1.8,
                label="Experiment B"
            )

            ax.set_title(title)
            ax.set_ylabel("Gating value")

            style_legend(ax)

        axes[-1].set_xlabel("Time (ms)")

        fig.tight_layout()

        st.pyplot(fig, use_container_width=True)
        plt.close(fig)


    # ---------- EXPERIMENTAL DATA ----------

    st.divider()

    st.subheader("Experimental data")

    comparison_data = pd.DataFrame({
        "Time (ms)": results_a["time"],
        "Voltage A (mV)": results_a["voltage"],
        "Voltage B (mV)": results_b["voltage"],
        "Sodium current A": results_a["I_Na"],
        "Sodium current B": results_b["I_Na"],
        "Potassium current A": results_a["I_K"],
        "Potassium current B": results_b["I_K"]
    })

    st.caption(
        "Preview of the first 20 rows. "
        "The CSV download contains the complete dataset."
    )

    st.dataframe(
        comparison_data.head(20),
        use_container_width=True
    )

    csv_data = comparison_data.to_csv(index=False)

    st.download_button(
        "Download complete comparison data (CSV)",
        data=csv_data,
        file_name="action_potential_comparison.csv",
        mime="text/csv",
        use_container_width=True
    )


    # ---------- INTERPRETATION ----------

    st.divider()

    st.subheader("Experiment interpretation")

    st.write(
        "Compare the two voltage curves. Look at their peak voltages, "
        "spike counts and ionic currents. Notice how changing sodium "
        "or potassium conductance affects the model's response."
    )

    st.info(
        "These are simulations using the Hodgkin–Huxley model, "
        "not measurements from a real neuron."
    )


else:

    st.info(
        "Configure both experiments and click Run comparison "
        "to view their results."
    )
