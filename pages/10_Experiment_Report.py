
import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape

from src.simulator import run_simulation
from src.analysis import analyse_simulation
from src.theme import apply_theme
from src.visualizations import get_plot_theme


st.set_page_config(
    page_title="Experiment Report",
    page_icon="📄",
    layout="wide"
)

apply_theme()

# --------------------------------------------------
# PAGE TITLE
# --------------------------------------------------

st.title("Experiment report")
st.caption(
    "Generate scientific reports from Hodgkin–Huxley "
    "action potential simulations."
)

st.divider()

# --------------------------------------------------
# EXPERIMENT DETAILS
# --------------------------------------------------

st.subheader("1. Experiment details")

experiment_name = st.text_input(
    "Experiment title",
    value="Action Potential Simulation"
)

researcher = st.text_input(
    "Researcher name",
    placeholder="Enter your name (optional)"
)

st.divider()

# --------------------------------------------------
# SIMULATION PARAMETERS
# --------------------------------------------------

st.subheader("2. Simulation parameters")

col1, col2 = st.columns(2)

with col1:

    stimulus = st.slider(
        "Stimulus strength (µA/cm²)",
        min_value=0.0,
        max_value=30.0,
        value=10.0,
        step=0.5
    )

    sodium = st.slider(
        "Maximum sodium conductance",
        min_value=20.0,
        max_value=180.0,
        value=120.0,
        step=5.0
    )

with col2:

    potassium = st.slider(
        "Maximum potassium conductance",
        min_value=10.0,
        max_value=80.0,
        value=36.0,
        step=2.0
    )

    duration = st.slider(
        "Stimulus duration (ms)",
        min_value=1,
        max_value=40,
        value=30
    )

simulation_time = st.slider(
    "Total simulation time (ms)",
    min_value=40,
    max_value=120,
    value=70,
    step=5
)

st.divider()

# --------------------------------------------------
# RUN EXPERIMENT
# --------------------------------------------------

if st.button("Run experiment", use_container_width=True):

    with st.spinner("Running simulation and analysing results..."):

        results = run_simulation(
            I_amp=stimulus,
            g_Na_value=sodium,
            g_K_value=potassium,
            stim_start=10,
            stim_duration=duration,
            t_end=simulation_time
        )

        analysis = analyse_simulation(results)

        st.session_state.report_results = results
        st.session_state.report_analysis = analysis

        st.session_state.report_parameters = {
            "name": experiment_name,
            "researcher": researcher,
            "stimulus": stimulus,
            "sodium": sodium,
            "potassium": potassium,
            "duration": duration,
            "simulation_time": simulation_time
        }

    st.success("Experiment completed successfully!")


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

if "report_results" in st.session_state:

    results = st.session_state.report_results
    analysis = st.session_state.report_analysis
    parameters = st.session_state.report_parameters

    st.divider()
    st.header("3. Experimental results")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Peak voltage",
        f"{analysis['peak_voltage']:.2f} mV"
    )

    col2.metric(
        "Detected spikes",
        analysis["spike_count"]
    )

    col3.metric(
        "Resting voltage",
        f"{analysis['resting_voltage']:.2f} mV"
    )

    st.divider()

    # --------------------------------------------------
    # GRAPH STYLE
    # --------------------------------------------------

    plot_theme = get_plot_theme()

    bg = plot_theme["background"]
    fg = plot_theme["text"]
    grid = plot_theme["border"]
    teal = plot_theme["accent"]
    sage = plot_theme["secondary"]
    muted = plot_theme["muted"]

    # --------------------------------------------------
    # VOLTAGE GRAPH
    # --------------------------------------------------

    st.subheader("4. Membrane voltage")

    fig1, ax1 = plt.subplots(figsize=(11, 4))

    fig1.patch.set_facecolor(bg)
    ax1.set_facecolor(bg)

    ax1.plot(
        results["time"],
        results["voltage"],
        color=teal,
        linewidth=2,
        label="Membrane voltage"
    )

    ax1.axhline(
        -65,
        color=muted,
        linestyle="--",
        alpha=0.7,
        label="Resting potential"
    )

    ax1.set_title(
        "Membrane potential",
        color=fg,
        pad=12
    )

    ax1.set_xlabel("Time (ms)", color=fg)
    ax1.set_ylabel("Voltage (mV)", color=fg)

    ax1.tick_params(colors=fg)
    ax1.grid(color=grid, alpha=0.2)

    ax1.legend(
        facecolor=bg,
        labelcolor=fg,
        edgecolor=grid
    )

    for spine in ax1.spines.values():
        spine.set_color(grid)

    fig1.tight_layout()

    st.pyplot(fig1, use_container_width=True)

    st.divider()

    # --------------------------------------------------
    # IONIC CURRENT GRAPH
    # --------------------------------------------------

    st.subheader("5. Ionic currents")

    fig2, ax2 = plt.subplots(figsize=(11, 4))

    fig2.patch.set_facecolor(bg)
    ax2.set_facecolor(bg)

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
        color=muted,
        linewidth=1.5,
        label="Leak current"
    )

    ax2.set_title(
        "Ionic currents",
        color=fg,
        pad=12
    )

    ax2.set_xlabel("Time (ms)", color=fg)
    ax2.set_ylabel("Current (µA/cm²)", color=fg)

    ax2.tick_params(colors=fg)
    ax2.grid(color=grid, alpha=0.2)

    ax2.legend(
        facecolor=bg,
        labelcolor=fg,
        edgecolor=grid
    )

    for spine in ax2.spines.values():
        spine.set_color(grid)

    fig2.tight_layout()

    st.pyplot(fig2, use_container_width=True)

    st.divider()

    # --------------------------------------------------
    # PDF REPORT
    # --------------------------------------------------

    st.subheader("6. Generate PDF report")

    st.write(
        "Export a scientific report containing your experiment "
        "details, simulation parameters, numerical results, "
        "scientific interpretation and graphs."
    )

    if st.button("Generate PDF report", use_container_width=True):

        try:

            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import cm
            from reportlab.platypus import (
                SimpleDocTemplate,
                Paragraph,
                Spacer,
                Table,
                TableStyle,
                Image,
                PageBreak
            )

            pdf_buffer = BytesIO()

            document = SimpleDocTemplate(
                pdf_buffer,
                pagesize=A4,
                rightMargin=1.5 * cm,
                leftMargin=1.5 * cm,
                topMargin=1.5 * cm,
                bottomMargin=1.5 * cm
            )

            styles = getSampleStyleSheet()

            title_style = ParagraphStyle(
                "ReportTitle",
                parent=styles["Title"],
                textColor=colors.HexColor("#276B59"),
                fontSize=18,
                leading=23,
                spaceAfter=12
            )

            heading_style = ParagraphStyle(
                "ReportHeading",
                parent=styles["Heading2"],
                textColor=colors.HexColor("#276B59"),
                fontSize=13,
                spaceBefore=10,
                spaceAfter=8
            )

            normal_style = ParagraphStyle(
                "ReportNormal",
                parent=styles["Normal"],
                fontSize=9,
                leading=14
            )

            story = []

            # Report title

            story.append(
                Paragraph(
                    "ACTION POTENTIAL EXPERIMENT REPORT",
                    title_style
                )
            )

            story.append(
                Paragraph(
                    "Hodgkin–Huxley membrane simulation",
                    normal_style
                )
            )

            story.append(Spacer(1, 15))

            # Experiment details

            story.append(
                Paragraph("Experiment details", heading_style)
            )

            story.append(
                Paragraph(
                    f"<b>Experiment:</b> {escape(str(parameters['name']))}",
                    normal_style
                )
            )

            story.append(
                Paragraph(
                    f"<b>Researcher:</b> "
                    f"{escape(str(parameters['researcher'] or 'Not specified'))}",
                    normal_style
                )
            )

            story.append(
                Paragraph(
                    f"<b>Date:</b> {datetime.now().strftime('%d-%m-%Y %H:%M')}",
                    normal_style
                )
            )

            story.append(Spacer(1, 15))

            # Parameter table

            story.append(
                Paragraph("Experimental parameters", heading_style)
            )

            parameter_data = [
                ["Parameter", "Value"],
                ["Stimulus strength", f"{parameters['stimulus']} µA/cm²"],
                ["Stimulus duration", f"{parameters['duration']} ms"],
                ["Sodium conductance", str(parameters["sodium"])],
                ["Potassium conductance", str(parameters["potassium"])],
                ["Simulation duration", f"{parameters['simulation_time']} ms"]
            ]

            parameter_table = Table(
                parameter_data,
                colWidths=[8 * cm, 8 * cm],
                repeatRows=1
            )

            parameter_table.setStyle(
                TableStyle([
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        colors.HexColor("#276B59")
                    ),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5D1")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                        colors.white,
                        colors.HexColor("#F0F7F4")
                    ]),
                    ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor("#263238")),
                    ("PADDING", (0, 0), (-1, -1), 7),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
                ])
            )

            story.append(parameter_table)
            story.append(Spacer(1, 15))

            # Numerical results

            story.append(
                Paragraph("Numerical results", heading_style)
            )

            result_data = [
                ["Measurement", "Result"],
                ["Resting voltage", f"{analysis['resting_voltage']:.2f} mV"],
                ["Peak voltage", f"{analysis['peak_voltage']:.2f} mV"],
                ["Minimum voltage", f"{analysis['minimum_voltage']:.2f} mV"],
                ["Time of peak voltage", f"{analysis['peak_time']:.2f} ms"],
                ["Detected spike count", str(analysis["spike_count"])]
            ]

            result_table = Table(
                result_data,
                colWidths=[8 * cm, 8 * cm],
                repeatRows=1
            )

            result_table.setStyle(
                TableStyle([
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        colors.HexColor("#276B59")
                    ),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5D1")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                        colors.white,
                        colors.HexColor("#F0F7F4")
                    ]),
                    ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor("#263238")),
                    ("PADDING", (0, 0), (-1, -1), 7)
                ])
            )

            story.append(result_table)
            story.append(Spacer(1, 15))

            # Scientific interpretation

            story.append(
                Paragraph("Scientific interpretation", heading_style)
            )

            if analysis["spike_count"] > 0:

                interpretation = (
                    "At least one positive local voltage peak was detected "
                    "by the simulation's spike detection method."
                )

            else:

                interpretation = (
                    "No positive local voltage peak was detected "
                    "by the simulation's spike detection method."
                )

            story.append(
                Paragraph(interpretation, normal_style)
            )

            story.append(Spacer(1, 8))

            story.append(
                Paragraph(
                    "The Hodgkin–Huxley model describes changes in "
                    "membrane voltage using sodium, potassium and "
                    "leak ionic currents.",
                    normal_style
                )
            )

            story.append(Spacer(1, 15))

            # Voltage graph

            story.append(
                Paragraph("Membrane potential graph", heading_style)
            )

            voltage_buffer = BytesIO()

            fig1.savefig(
                voltage_buffer,
                format="png",
                dpi=150,
                bbox_inches="tight",
                facecolor="white"
            )

            voltage_buffer.seek(0)

            story.append(
                Image(
                    voltage_buffer,
                    width=16 * cm,
                    height=6 * cm
                )
            )

            story.append(Spacer(1, 15))

            # Ionic current graph

            story.append(
                Paragraph("Ionic current graph", heading_style)
            )

            current_buffer = BytesIO()

            fig2.savefig(
                current_buffer,
                format="png",
                dpi=150,
                bbox_inches="tight",
                facecolor="white"
            )

            current_buffer.seek(0)

            story.append(
                Image(
                    current_buffer,
                    width=16 * cm,
                    height=6 * cm
                )
            )

            story.append(Spacer(1, 15))

            story.append(
                Paragraph(
                    "Generated using the Action Potential Explorer "
                    "Hodgkin–Huxley simulation.",
                    styles["Italic"]
                )
            )

            document.build(story)

            pdf_buffer.seek(0)

            st.download_button(
                "Download PDF report",
                data=pdf_buffer.getvalue(),
                file_name="action_potential_experiment_report.pdf",
                mime="application/pdf",
                use_container_width=True
            )

            st.success("PDF report generated successfully!")

        except ImportError:

            st.error(
                "The PDF library is not installed in your environment."
            )

            st.code(
                "C:\\Users\\parul\\anaconda3\\python.exe "
                "-m pip install reportlab"
            )

    st.divider()

    # --------------------------------------------------
    # CSV DOWNLOAD
    # --------------------------------------------------

    st.subheader("7. Download raw experimental data")

    dataframe = pd.DataFrame({
        "Time (ms)": results["time"],
        "Voltage (mV)": results["voltage"],
        "Sodium current": results["I_Na"],
        "Potassium current": results["I_K"],
        "Leak current": results["I_L"]
    })

    st.download_button(
        "Download CSV data",
        data=dataframe.to_csv(index=False),
        file_name="experiment_results.csv",
        mime="text/csv",
        use_container_width=True
    )

    plt.close(fig1)
    plt.close(fig2)
