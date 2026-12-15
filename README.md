

# NeuroPulse

### INTERACTIVE COMPUTATIONAL NEUROSCIENCE LABORATORY

**NeuroPulse** is an interactive computational neuroscience project designed to explore neuronal excitability, ion-channel dynamics, action-potential generation, and neuronal recovery through computational simulations.

Built using Python and Streamlit, it provides an interactive environment for conducting neuronal experiments, analysing simulation results, comparing experimental conditions, and learning the underlying neuroscience.

## Project Overview

NeuroPulse uses the Hodgkin–Huxley model to simulate the electrical behaviour of neurons.

Users can modify simulation parameters, observe changes in membrane potential, investigate sodium and potassium channel dynamics, and explore how neurons respond to different electrical stimuli.

The project combines computational modelling with interactive visualisation and educational tools to make fundamental concepts in cellular neuroscience easier to explore.



## Application Screenshots

### NeuroPulse Homepage
![NeuroPulse Homepage](assets/homepage.png)

### Neuron Laboratory
![Neuron Laboratory](assets/neuron-laboratory.png)

### Scientific Analysis
![Scientific Analysis](assets/scientific-analysis.png)

### Digital Lab Notebook
![Digital Lab Notebook](assets/digital-lab-notebook.png)


## Features

The website contains ten interactive sections:

1. **Neuron Laboratory** – Run neuronal simulations and explore the effects of changing stimulation and channel parameters.
2. **Animated Neuron Explorer** – Explore the visual representation of neuronal activity.
3. **Scientific Analysis** – Investigate resting membrane potential, firing thresholds, paired-pulse responses, and neuronal recovery.
4. **Compare Experiments** – Compare simulation results under different experimental conditions.
5. **Experiment Challenges** – Explore neuroscience concepts through interactive challenges.
6. **Learn Mode** – Understand the scientific principles behind neuronal activity.
7. **Digital Lab Notebook** – Save, organise, review, and export experimental records.
8. **Neuron Glossary** – Explore important terminology related to neuronal physiology.
9. **Random Experiment** – Generate experimental conditions for exploration.
10. **Experiment Report** – Generate downloadable PDF reports of experimental results.

## Scientific Foundation

The project is based on the **Hodgkin–Huxley model**, a mathematical model describing how ionic currents across a neuronal membrane generate action potentials.

The model incorporates:

- Sodium (\(Na^+\)) conductance
- Potassium (\(K^+\)) conductance
- Leak conductance
- Membrane capacitance
- Voltage-dependent gating variables: \(m\), \(h\), and \(n\)

The simulations allow exploration of:

- Resting membrane potential
- Action-potential generation
- Firing threshold
- Ionic currents
- Ion-channel gating dynamics
- Paired-pulse responses
- Neuronal recovery following stimulation

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web application |
| NumPy | Numerical computations |
| SciPy | Differential equation solving |
| Matplotlib | Scientific plotting |
| Plotly | Interactive visualisation |
| Pandas | Data handling |
| SQLite | Local experiment storage |
| ReportLab | PDF report generation |

## Project Structure

```text
NeuroPulse/
│
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── assets/
│
├── notebooks/
│   └── action_potential_simulator.ipynb
│
├── pages/
│   ├── 1_Neuron_Laboratory.py
│   ├── 2_Animated_Neuron_Explorer.py
│   ├── 3_Scientific_Analysis.py
│   ├── 4_Compare_Experiments.py
│   ├── 5_Experiment_Challenges.py
│   ├── 6_Learn_Mode.py
│   ├── 7_Digital_Lab_Notebook.py
│   ├── 8_Neuron_Glossary.py
│   ├── 9_Random_Experiment.py
│   └── 10_Experiment_Report.py
│
├── results/
│
└── src/
    ├── analysis.py
    ├── database.py
    ├── simulator.py
    ├── theme.py
    └── visualizations.py
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/parul-yt-git/NeuroPulse.git
cd NeuroPulse
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

**Windows:**
```bash
venv\Scripts\activate
```

**macOS / Linux:**
```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run NeuroPulse

```bash
streamlit run app.py
```

The application will open in your browser at the local address displayed in the terminal.

## Jupyter Notebook

The original computational implementation is included in the `notebooks/` directory.

It contains the development and exploration of the Hodgkin–Huxley model, including numerical simulations, ionic currents, gating variables, threshold analysis, and paired-pulse experiments.

## Data Storage

Experimental records are stored locally using SQLite.

The local database file (`experiments.db`) is excluded from version control. Experiment records are not automatically synchronised across devices.

## Project Goal

The goal of NeuroPulse is to create an interactive computational environment for understanding neuronal electrophysiology through mathematical modelling, simulation, and scientific analysis.

---

*NeuroPulse — Exploring the computational principles of neuronal excitability.*

