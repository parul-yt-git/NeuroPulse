
import streamlit as st
import pandas as pd
from datetime import datetime

from src.database import (
    create_table,
    add_experiment,
    get_experiments,
    delete_experiment,
    clear_experiments
)

from src.theme import apply_theme


# ---------- PAGE SETUP ----------

st.set_page_config(
    page_title="Digital Lab Notebook",
    layout="wide"
)

apply_theme()

create_table()


# ---------- HEADER ----------

st.title("Digital lab notebook")

st.caption(
    "Record, organise and review your neuroscience experiments."
)

st.divider()


# ---------- RECORD A NEW EXPERIMENT ----------

st.subheader("Record a new experiment")

with st.form("experiment_form"):

    experiment_name = st.text_input(
        "Experiment name",
        placeholder="Example: Effect of reduced sodium conductance"
    )

    col1, col2 = st.columns(2)

    with col1:

        stimulus = st.number_input(
            "Stimulus strength (µA/cm²)",
            min_value=0.0,
            max_value=100.0,
            value=10.0
        )

        sodium = st.number_input(
            "Sodium conductance",
            min_value=0.0,
            max_value=300.0,
            value=120.0
        )

    with col2:

        potassium = st.number_input(
            "Potassium conductance",
            min_value=0.0,
            max_value=200.0,
            value=36.0
        )

        duration = st.number_input(
            "Stimulus duration (ms)",
            min_value=1.0,
            max_value=100.0,
            value=30.0
        )

    observation = st.text_area(
        "Experimental observations",
        placeholder="Describe what you observed in the simulation..."
    )

    submitted = st.form_submit_button(
        "Save experiment",
        use_container_width=True
    )

    if submitted:

        if not experiment_name.strip():

            st.warning("Please enter an experiment name.")

        else:

            add_experiment(
                date=datetime.now().strftime("%d-%m-%Y %H:%M"),
                experiment=experiment_name.strip(),
                stimulus=stimulus,
                sodium=sodium,
                potassium=potassium,
                duration=duration,
                observations=observation
            )

            st.success("Experiment saved successfully!")


# ---------- EXPERIMENT HISTORY ----------

st.divider()

st.subheader("Experiment history")

database_records = get_experiments()

records = [
    {
        "ID": row[0],
        "Date": row[1],
        "Experiment": row[2],
        "Stimulus": row[3],
        "Na Conductance": row[4],
        "K Conductance": row[5],
        "Duration": row[6],
        "Observations": row[7]
    }
    for row in database_records
]


if records:

    st.write(
        f"Total experiments recorded: **{len(records)}**"
    )

    # ---------- SEARCH ----------

    st.subheader("Search and organise")

    search_query = st.text_input(
        "Search experiments",
        placeholder="Search by name, date or observations..."
    )

    filtered_records = [
        record for record in records
        if search_query.lower() in str(record).lower()
    ]

    sort_option = st.selectbox(
        "Sort experiments by",
        [
            "Newest first",
            "Oldest first",
            "Highest stimulus",
            "Lowest stimulus",
            "Highest sodium conductance",
            "Highest potassium conductance"
        ]
    )

    if sort_option == "Newest first":

        filtered_records.sort(
            key=lambda x: x["ID"],
            reverse=True
        )

    elif sort_option == "Oldest first":

        filtered_records.sort(
            key=lambda x: x["ID"]
        )

    elif sort_option == "Highest stimulus":

        filtered_records.sort(
            key=lambda x: x["Stimulus"],
            reverse=True
        )

    elif sort_option == "Lowest stimulus":

        filtered_records.sort(
            key=lambda x: x["Stimulus"]
        )

    elif sort_option == "Highest sodium conductance":

        filtered_records.sort(
            key=lambda x: x["Na Conductance"],
            reverse=True
        )

    elif sort_option == "Highest potassium conductance":

        filtered_records.sort(
            key=lambda x: x["K Conductance"],
            reverse=True
        )


    # ---------- DISPLAY RECORDS ----------

    if filtered_records:

        dataframe = pd.DataFrame(filtered_records)

        st.dataframe(
            dataframe.drop(columns=["ID"]),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download laboratory notebook (CSV)",
            data=dataframe.drop(columns=["ID"]).to_csv(index=False),
            file_name="neuroscience_lab_notebook.csv",
            mime="text/csv",
            use_container_width=True
        )

        # ---------- REVIEW INDIVIDUAL EXPERIMENT ----------

        st.divider()

        st.subheader("Review an experiment")

        selected_experiment = st.selectbox(
            "Select an experiment",
            options=range(len(filtered_records)),
            format_func=lambda x: filtered_records[x]["Experiment"]
        )

        selected_record = filtered_records[selected_experiment]

        st.markdown(f"**{selected_record['Experiment']}**")

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Stimulus",
                f"{selected_record['Stimulus']} µA/cm²"
            )

        with col2:

            st.metric(
                "Sodium conductance",
                selected_record["Na Conductance"]
            )

        with col3:

            st.metric(
                "Potassium conductance",
                selected_record["K Conductance"]
            )

        st.write("**Date:**", selected_record["Date"])

        st.write(
            "**Stimulus duration:**",
            selected_record["Duration"],
            "ms"
        )

        st.write("**Observations:**")

        observations = selected_record["Observations"] or ""

        st.write(
            observations if observations.strip()
            else "No observations recorded."
        )


        # ---------- DELETE INDIVIDUAL EXPERIMENT ----------

        st.divider()

        st.subheader("Delete an experiment")

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this experiment.",
            key="confirm_individual_delete"
        )

        if st.button(
            "Delete selected experiment",
            disabled=not confirm_delete
        ):

            delete_experiment(selected_record["ID"])

            st.success("Experiment deleted successfully!")

            st.rerun()

    else:

        st.info("No matching experiments found.")


    # ---------- CLEAR ALL RECORDS ----------

    st.divider()

    st.subheader("Manage experiment history")

    if st.button("Clear all experiment records"):

        clear_experiments()

        st.success("Experiment history cleared.")

        st.rerun()


else:

    st.info(
        "No experiments recorded yet. Save your first experiment above!"
    )


# ---------- FOOTER ----------

st.divider()

st.caption(
    "Experiments are stored in a local SQLite database."
)
