
import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from src.simulator import run_simulation, run_paired_pulse_simulation
from src.analysis import analyse_simulation
from src.theme import apply_theme
from src.visualizations import get_plot_theme


# ---------- PAGE SETUP ----------

st.set_page_config(
    page_title="Scientific Analysis",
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



def style_graph(fig, ax):
    fig.patch.set_facecolor(graph_bg)
    ax.set_facecolor(graph_bg)

    ax.tick_params(colors=muted_color)

    ax.xaxis.label.set_color(text_color)
    ax.yaxis.label.set_color(text_color)

    ax.grid(
        True,
        color=grid_color,
        alpha=0.25,
        linewidth=0.7
    )

    for spine in ax.spines.values():
        spine.set_color(grid_color)


# ---------- HEADER ----------

st.title("Scientific analysis")

st.caption(
    "Examine neuronal electrical activity through "
    "measurements, graphs and experimental data."
)

st.divider()


# ---------- EXPERIMENT CONFIGURATION ----------

st.subheader("Experiment configuration")

col1, col2 = st.columns(2)

with col1:

    stimulus = st.slider(
        "Stimulus strength",
        0.0, 20.0, 10.0, 0.5,
        key="analysis_stimulus"
    )

    duration = st.slider(
        "Stimulus duration (ms)",
        1.0, 40.0, 30.0, 1.0,
        key="analysis_duration"
    )

with col2:

    sodium = st.slider(
        "Sodium conductance",
        30.0, 180.0, 120.0, 5.0,
        key="analysis_sodium"
    )

    potassium = st.slider(
        "Potassium conductance",
        10.0, 70.0, 36.0, 2.0,
        key="analysis_potassium"
    )


if st.button(
    "Analyse experiment",
    use_container_width=True
):

    results = run_simulation(
        I_amp=stimulus,
        g_Na_value=sodium,
        g_K_value=potassium,
        stim_start=10,
        stim_duration=duration,
        t_end=70
    )

    measurements = analyse_simulation(results)

    st.session_state["analysis_results"] = results
    st.session_state["analysis_measurements"] = measurements


# ---------- DISPLAY ANALYSIS ----------

if "analysis_results" in st.session_state:

    results = st.session_state["analysis_results"]
    measurements = st.session_state["analysis_measurements"]

    st.divider()

    # ---------- KEY MEASUREMENTS ----------

    st.subheader("Key experimental measurements")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Peak voltage",
        f"{measurements['peak_voltage']:.2f} mV"
    )

    c2.metric(
        "Resting voltage",
        f"{measurements['resting_voltage']:.2f} mV"
    )

    c3.metric(
        "Spike count",
        measurements["spike_count"]
    )

    c4, c5 = st.columns(2)

    c4.metric(
        "Time to peak",
        f"{measurements['peak_time']:.2f} ms"
    )

    c5.metric(
        "Minimum voltage",
        f"{measurements['minimum_voltage']:.2f} mV"
    )


    # ---------- MEMBRANE VOLTAGE ----------

    st.divider()

    st.subheader("Membrane voltage analysis")

    fig, ax = plt.subplots(figsize=(12, 4))

    style_graph(fig, ax)

    ax.plot(
        results["time"],
        results["voltage"],
        color=teal,
        linewidth=2
    )

    ax.axhline(
        0,
        color=neutral,
        linestyle="--",
        alpha=0.7,
        linewidth=1
    )

    ax.set_xlabel("Time (ms)")
    ax.set_ylabel("Voltage (mV)")

    fig.tight_layout()

    st.pyplot(fig)
    plt.close(fig)


    # ---------- IONIC CURRENTS ----------

    st.divider()

    st.subheader("Ionic current analysis")

    fig2, ax2 = plt.subplots(figsize=(12, 4))

    style_graph(fig2, ax2)

    ax2.plot(
        results["time"],
        results["I_Na"],
        color=teal,
        linewidth=1.8,
        label="Sodium current"
    )

    ax2.plot(
        results["time"],
        results["I_K"],
        color=sage,
        linewidth=1.8,
        label="Potassium current"
    )

    ax2.plot(
        results["time"],
        results["I_L"],
        color=neutral,
        linewidth=1.8,
        label="Leak current"
    )

    ax2.set_xlabel("Time (ms)")
    ax2.set_ylabel("Current (µA/cm²)")

    legend = ax2.legend(
        facecolor=graph_bg,
        edgecolor=grid_color
    )

    for label in legend.get_texts():
        label.set_color(text_color)

    fig2.tight_layout()

    st.pyplot(fig2)
    plt.close(fig2)


    # ---------- EXPERIMENTAL DATA ----------

    st.divider()

    st.subheader("Experimental data")

    data = pd.DataFrame({
        "Time (ms)": results["time"],
        "Voltage (mV)": results["voltage"],
        "Sodium Current": results["I_Na"],
        "Potassium Current": results["I_K"],
        "Leak Current": results["I_L"],
        "Sodium Opening": results["P_Na"],
        "Potassium Opening": results["P_K"]
    })

    st.dataframe(
        data,
        use_container_width=True,
        height=350
    )

    st.download_button(
        "Download experimental data (CSV)",
        data=data.to_csv(index=False),
        file_name="neuron_scientific_analysis.csv",
        mime="text/csv",
        use_container_width=True
    )


    # ---------- SPIKE DETECTION ----------

    st.divider()

    st.subheader("Spike detection")

    st.write(
        f"Number of detected positive local voltage peaks: "
        f"{measurements['spike_count']}"
    )

    if len(measurements["spike_times"]) > 0:

        spike_table = pd.DataFrame({
            "Detected spike": np.arange(
                1,
                len(measurements["spike_times"]) + 1
            ),
            "Time (ms)": measurements["spike_times"]
        })

        st.dataframe(
            spike_table,
            use_container_width=True
        )

    else:

        st.info("No positive local voltage peaks detected.")

else:

    st.info(
        "Configure your experiment and click Analyse experiment "
        "to view the results."
    )

# ---------- RESTING POTENTIAL VALIDATION ----------

st.divider()

st.subheader("Resting potential validation")

st.write(
    "Test whether the Hodgkin-Huxley model maintains "
    "its resting membrane potential in the absence "
    "of external electrical stimulation."
)

st.caption(
    "This experiment runs the model without an external "
    "stimulus, using the standard sodium and potassium "
    "conductances."
)

if st.button(
    "Run resting potential validation",
    use_container_width=True
):

    resting_results = run_simulation(
        I_amp=0.0,
        g_Na_value=120.0,
        g_K_value=36.0,
        stim_start=10.0,
        stim_duration=30.0,
        t_end=70.0
    )

    resting_voltage = resting_results["voltage"]
    resting_time = resting_results["time"]

    initial_voltage = resting_voltage[0]
    final_voltage = resting_voltage[-1]

    maximum_deviation = np.max(
        np.abs(resting_voltage - initial_voltage)
    )

    st.session_state["resting_validation"] = {
        "results": resting_results,
        "initial": initial_voltage,
        "final": final_voltage,
        "deviation": maximum_deviation
    }


if "resting_validation" in st.session_state:

    validation = st.session_state["resting_validation"]

    resting_results = validation["results"]

    st.divider()

    st.subheader("Validation results")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Initial voltage",
        f"{validation['initial']:.3f} mV"
    )

    c2.metric(
        "Final voltage",
        f"{validation['final']:.3f} mV"
    )

    c3.metric(
        "Maximum deviation",
        f"{validation['deviation']:.4f} mV"
    )

    if validation["deviation"] < 0.1:

        st.success(
            "Resting potential maintained. "
            "The membrane voltage remains stable "
            "without external stimulation."
        )

    else:

        st.warning(
            "The membrane voltage deviated from its "
            "initial resting value. Further investigation "
            "may be needed."
        )

    st.subheader("Resting membrane voltage")

    fig_rest, ax_rest = plt.subplots(figsize=(12, 4))

    style_graph(fig_rest, ax_rest)

    ax_rest.plot(
        resting_results["time"],
        resting_results["voltage"],
        color=teal,
        linewidth=2,
        label="Membrane voltage"
    )

    ax_rest.axhline(
        -65,
        color=neutral,
        linestyle="--",
        linewidth=1.2,
        label="Initial resting potential"
    )

    ax_rest.set_xlabel("Time (ms)")
    ax_rest.set_ylabel("Voltage (mV)")
    ax_rest.legend()

    fig_rest.tight_layout()

    st.pyplot(fig_rest)
    plt.close(fig_rest)


# ---------- FIRING THRESHOLD ANALYSER ----------

st.divider()

st.subheader("Firing-threshold analysis")

st.write(
    "Investigate how stimulus strength affects neuronal firing "
    "and identify the approximate current threshold required "
    "to generate an action potential."
)

st.caption(
    "This experiment uses the standard Hodgkin-Huxley "
    "conductances and applies a constant current throughout "
    "the simulation, following the original notebook."
)

if st.button(
    "Run firing-threshold analysis",
    use_container_width=True
):

    # Coarse threshold sweep
    coarse_currents = np.arange(0, 13, 1)

    coarse_peaks = []

    progress = st.progress(0)

    for i, current in enumerate(coarse_currents):

        test = run_simulation(
            I_amp=float(current),
            g_Na_value=120.0,
            g_K_value=36.0,
            stim_start=0.0,
            stim_duration=60.0,
            t_end=60.0
        )

        coarse_peaks.append(
            float(np.max(test["voltage"]))
        )

        progress.progress(
            (i + 1) / len(coarse_currents)
        )

    # Fine threshold sweep
    fine_currents = np.round(
        np.arange(2.0, 3.01, 0.1), 1
    )

    fine_peaks = []

    for current in fine_currents:

        test = run_simulation(
            I_amp=float(current),
            g_Na_value=120.0,
            g_K_value=36.0,
            stim_start=0.0,
            stim_duration=60.0,
            t_end=60.0
        )

        fine_peaks.append(
            float(np.max(test["voltage"]))
        )

    st.session_state["threshold_results"] = {
        "coarse_currents": coarse_currents,
        "coarse_peaks": coarse_peaks,
        "fine_currents": fine_currents,
        "fine_peaks": fine_peaks
    }


if "threshold_results" in st.session_state:

    threshold = st.session_state["threshold_results"]

    coarse_currents = threshold["coarse_currents"]
    coarse_peaks = threshold["coarse_peaks"]

    fine_currents = threshold["fine_currents"]
    fine_peaks = threshold["fine_peaks"]

    st.divider()

    st.subheader("Coarse threshold sweep")

    coarse_data = pd.DataFrame({
        "Stimulus strength (µA/cm²)": coarse_currents,
        "Maximum voltage (mV)": coarse_peaks,
        "Response": [
            "Action potential" if peak > 0
            else "No full spike"
            for peak in coarse_peaks
        ]
    })

    st.dataframe(
        coarse_data,
        use_container_width=True
    )

    # Identify approximate threshold
    spiking_indices = np.where(
        np.array(coarse_peaks) > 0
    )[0]

    if len(spiking_indices) > 0:

        approximate_threshold = coarse_currents[
            spiking_indices[0]
        ]

        st.metric(
            "Approximate threshold from coarse sweep",
            f"{approximate_threshold:.1f} µA/cm²"
        )

    else:

        st.warning(
            "No full action potential was detected "
            "within the tested coarse stimulus range."
        )

    # Coarse sweep graph
    st.subheader("Effect of stimulus strength")

    fig_threshold, ax_threshold = plt.subplots(
        figsize=(12, 4)
    )

    style_graph(fig_threshold, ax_threshold)

    ax_threshold.plot(
        coarse_currents,
        coarse_peaks,
        marker="o",
        color=teal,
        linewidth=2
    )

    ax_threshold.axhline(
        0,
        color=neutral,
        linestyle="--",
        label="0 mV spike criterion"
    )

    ax_threshold.set_xlabel(
        "Stimulus strength (µA/cm²)"
    )

    ax_threshold.set_ylabel(
        "Maximum voltage (mV)"
    )

    ax_threshold.legend()

    fig_threshold.tight_layout()

    st.pyplot(fig_threshold)
    plt.close(fig_threshold)

    # Fine sweep
    st.divider()

    st.subheader("Fine threshold sweep")

    fine_data = pd.DataFrame({
        "Stimulus strength (µA/cm²)": fine_currents,
        "Maximum voltage (mV)": fine_peaks,
        "Response": [
            "Action potential" if peak > 0
            else "No full spike"
            for peak in fine_peaks
        ]
    })

    st.dataframe(
        fine_data,
        use_container_width=True
    )

    fine_spiking_indices = np.where(
        np.array(fine_peaks) > 0
    )[0]

    if len(fine_spiking_indices) > 0:

        fine_threshold = fine_currents[
            fine_spiking_indices[0]
        ]

        st.metric(
            "First spiking current in fine sweep",
            f"{fine_threshold:.1f} µA/cm²"
        )

    else:

        st.info(
            "No full action potential was detected "
            "in the fine sweep range of 2.0–3.0 µA/cm²."
        )

    # Fine sweep graph
    fig_fine, ax_fine = plt.subplots(
        figsize=(12, 4)
    )

    style_graph(fig_fine, ax_fine)

    ax_fine.plot(
        fine_currents,
        fine_peaks,
        marker="o",
        color=teal,
        linewidth=2
    )

    ax_fine.axhline(
        0,
        color=neutral,
        linestyle="--",
        label="0 mV spike criterion"
    )

    ax_fine.set_xlabel(
        "Stimulus strength (µA/cm²)"
    )

    ax_fine.set_ylabel(
        "Maximum voltage (mV)"
    )

    ax_fine.legend()

    fig_fine.tight_layout()

    st.pyplot(fig_fine)
    plt.close(fig_fine)


# ---------- PAIRED-PULSE AND NEURONAL RECOVERY ANALYSIS ----------

st.divider()

st.subheader("Paired-pulse and neuronal recovery analysis")

st.write(
    "Investigate how the interval between two electrical "
    "stimuli affects the neuron's ability to generate "
    "a second action potential."
)

st.caption(
    "The first pulse is followed by a second pulse after "
    "an adjustable interval. The response to the second "
    "pulse is examined separately."
)

st.markdown("### Experimental controls")

col1, col2 = st.columns(2)

with col1:
    first_current = st.slider(
        "First pulse strength (µA/cm²)",
        min_value=10.0,
        max_value=100.0,
        value=10.0,
        step=1.0,
        key="paired_first_current"
    )

    second_current = st.slider(
        "Second pulse strength (µA/cm²)",
        min_value=10.0,
        max_value=100.0,
        value=60.0,
        step=1.0,
        key="paired_second_current"
    )

with col2:
    pulse_gap = st.slider(
        "Interval between pulses (ms)",
        min_value=2.0,
        max_value=25.0,
        value=10.0,
        step=1.0,
        key="paired_pulse_gap"
    )

    pulse_duration = st.slider(
        "Pulse duration (ms)",
        min_value=1.0,
        max_value=5.0,
        value=2.0,
        step=0.5,
        key="paired_pulse_duration"
    )


if st.button(
    "Run paired-pulse experiment",
    use_container_width=True
):

    paired_results = run_paired_pulse_simulation(
        I1=first_current,
        I2=second_current,
        gap=pulse_gap,
        g_Na_value=120.0,
        g_K_value=36.0,
        pulse_duration=pulse_duration,
        t_end=60.0
    )

    st.session_state["paired_pulse_results"] = paired_results
    st.session_state["paired_pulse_settings"] = {
        "first_current": first_current,
        "second_current": second_current,
        "gap": pulse_gap,
        "duration": pulse_duration
    }


if "paired_pulse_results" in st.session_state:

    paired = st.session_state["paired_pulse_results"]
    settings = st.session_state["paired_pulse_settings"]

    paired_time = paired["time"]
    paired_voltage = paired["voltage"]
    second_start = paired["second_start"]

    st.divider()
    st.markdown("### Membrane response to two pulses")

    fig_paired, ax_paired = plt.subplots(figsize=(12, 4))

    style_graph(fig_paired, ax_paired)

    ax_paired.plot(
        paired_time,
        paired_voltage,
        color=teal,
        linewidth=2,
        label="Membrane voltage"
    )

    ax_paired.axvline(
        10.0,
        color=neutral,
        linestyle="--",
        label="First pulse"
    )

    ax_paired.axvline(
        second_start,
        color="#D6A85F",
        linestyle="--",
        label="Second pulse"
    )

    ax_paired.axhline(
        0,
        color=neutral,
        linestyle=":",
        linewidth=1
    )

    ax_paired.set_xlabel("Time (ms)")
    ax_paired.set_ylabel("Membrane voltage (mV)")
    ax_paired.legend()

    fig_paired.tight_layout()

    st.pyplot(fig_paired)
    plt.close(fig_paired)

    # Examine the first and second responses separately.
    first_mask = (
        (paired_time >= 10.0) &
        (paired_time < second_start)
    )

    second_mask = (
        (paired_time >= second_start) &
        (paired_time <= second_start + 15.0)
    )

    first_peak = float(np.max(paired_voltage[first_mask]))
    second_peak = float(np.max(paired_voltage[second_mask]))

    st.markdown("### Response measurements")

    c1, c2 = st.columns(2)

    c1.metric(
        "First response peak",
        f"{first_peak:.2f} mV"
    )

    c2.metric(
        "Second response peak",
        f"{second_peak:.2f} mV"
    )

    if first_peak > 0:

        st.success("The first pulse produced an action potential.")

        if second_peak > 0:
            st.success(
                "The second pulse also produced an action potential."
            )
        else:
            st.info(
                "The second pulse did not produce a full "
                "action potential at this interval and strength."
            )

    else:
        st.warning(
            "The first pulse did not produce a full action "
            "potential. Increase its strength before interpreting "
            "the recovery experiment."
        )

    # ---------- AUTOMATED RECOVERY ANALYSIS ----------

    st.divider()
    st.markdown("### Neuronal recovery curve")

    st.write(
        "The following analysis tests different intervals "
        "between pulses and estimates the minimum second-pulse "
        "strength that produces another action potential."
    )

    if st.button(
        "Calculate neuronal recovery curve",
        use_container_width=True
    ):

        recovery_gaps = [2, 5, 10, 15, 20, 25]
        recovery_currents = np.arange(10, 101, 2)

        recovery_thresholds = []

        progress = st.progress(0)
        total = len(recovery_gaps) * len(recovery_currents)
        completed = 0

        for gap_value in recovery_gaps:

            detected_threshold = None

            for current_value in recovery_currents:

                recovery_test = run_paired_pulse_simulation(
                    I1=first_current,
                    I2=float(current_value),
                    gap=float(gap_value),
                    g_Na_value=120.0,
                    g_K_value=36.0,
                    pulse_duration=pulse_duration,
                    t_end=60.0
                )

                test_time = recovery_test["time"]
                test_voltage = recovery_test["voltage"]
                test_second_start = recovery_test["second_start"]

                response_mask = (
                    (test_time >= test_second_start) &
                    (test_time <= test_second_start + 15.0)
                )

                second_response_peak = np.max(
                    test_voltage[response_mask]
                )

                if second_response_peak > 0:
                    detected_threshold = float(current_value)
                    completed += 1
                    progress.progress(completed / total)
                    break

                completed += 1
                progress.progress(completed / total)

            recovery_thresholds.append(detected_threshold)

        st.session_state["recovery_curve_results"] = {
            "gaps": recovery_gaps,
            "thresholds": recovery_thresholds
        }

    if "recovery_curve_results" in st.session_state:

        recovery = st.session_state["recovery_curve_results"]

        recovery_table = pd.DataFrame({
            "Pulse interval (ms)": recovery["gaps"],
            "Minimum second-pulse strength (µA/cm²)": [
                "Not detected" if value is None
                else value
                for value in recovery["thresholds"]
            ]
        })

        st.dataframe(
            recovery_table,
            use_container_width=True
        )

        valid_points = [
            (gap, threshold)
            for gap, threshold in zip(
                recovery["gaps"],
                recovery["thresholds"]
            )
            if threshold is not None
        ]

        if valid_points:

            recovery_x, recovery_y = zip(*valid_points)

            fig_recovery, ax_recovery = plt.subplots(
                figsize=(10, 4)
            )

            style_graph(fig_recovery, ax_recovery)

            ax_recovery.plot(
                recovery_x,
                recovery_y,
                marker="o",
                color=teal,
                linewidth=2
            )

            ax_recovery.set_xlabel("Interval between pulses (ms)")
            ax_recovery.set_ylabel(
                "Minimum second-pulse strength (µA/cm²)"
            )

            fig_recovery.tight_layout()

            st.pyplot(fig_recovery)
            plt.close(fig_recovery)

            st.caption(
                "Lower second-pulse thresholds indicate greater "
                "recovery of neuronal responsiveness."
            )

        else:

            st.warning(
                "No second action potentials were detected "
                "within the tested current range."
            )
