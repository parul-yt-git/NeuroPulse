
import streamlit as st
import matplotlib.pyplot as plt

from src.theme import DARK_THEMES, LIGHT_THEMES


def get_plot_theme():

    mode = st.session_state.get("appearance_mode", "Dark")

    if mode == "Dark":
        available_themes = DARK_THEMES
        default_palette = "Muted Teal"
    else:
        available_themes = LIGHT_THEMES
        default_palette = "Soft Lavender"

    palette = st.session_state.get(
        "selected_palette",
        default_palette
    )

    if palette not in available_themes:
        palette = default_palette

    colors = available_themes[palette]

    return {
        "background": colors["surface"],
        "text": colors["text"],
        "muted": colors["muted"],
        "accent": colors["accent"],
        "secondary": colors["secondary"],
        "border": colors["border"],
        "highlight": colors["highlight"],
    }


def style_plot(fig, ax, theme):

    fig.patch.set_facecolor(theme["background"])
    ax.set_facecolor(theme["background"])

    ax.tick_params(colors=theme["muted"])

    ax.xaxis.label.set_color(theme["text"])
    ax.yaxis.label.set_color(theme["text"])

    ax.title.set_color(theme["text"])

    ax.grid(
        color=theme["border"],
        alpha=0.5,
        linewidth=0.7
    )

    for spine in ax.spines.values():
        spine.set_color(theme["border"])


def create_voltage_plot(results):

    theme = get_plot_theme()

    fig, ax = plt.subplots(figsize=(11, 4))

    ax.plot(
        results["time"],
        results["voltage"],
        color=theme["accent"],
        linewidth=2.2,
        label="Membrane voltage"
    )

    ax.axhline(
        -65,
        color=theme["muted"],
        linestyle="--",
        alpha=0.8,
        label="Resting potential"
    )

    ax.set_xlabel("Time (ms)")
    ax.set_ylabel("Membrane potential (mV)")
    ax.set_title("Action Potential")

    ax.legend(
        facecolor=theme["background"],
        labelcolor=theme["text"],
        edgecolor=theme["border"]
    )

    style_plot(fig, ax, theme)

    fig.tight_layout()

    return fig


def create_current_plot(results):

    theme = get_plot_theme()

    fig, ax = plt.subplots(figsize=(11, 4))

    ax.plot(
        results["time"],
        results["I_Na"],
        color=theme["accent"],
        linewidth=1.8,
        label="Sodium current"
    )

    ax.plot(
        results["time"],
        results["I_K"],
        color=theme["secondary"],
        linewidth=1.8,
        label="Potassium current"
    )

    ax.plot(
        results["time"],
        results["I_L"],
        color=theme["muted"],
        linewidth=1.5,
        label="Leak current"
    )

    ax.set_xlabel("Time (ms)")
    ax.set_ylabel("Current (µA/cm²)")
    ax.set_title("Ionic Currents")

    ax.legend(
        facecolor=theme["background"],
        labelcolor=theme["text"],
        edgecolor=theme["border"]
    )

    style_plot(fig, ax, theme)

    fig.tight_layout()

    return fig
