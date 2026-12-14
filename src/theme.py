
import streamlit as st


# ============================================================
# 1. DARK MODE PALETTES
# ============================================================

DARK_THEMES = {
    "Muted Teal": {
        "background": "#0E1117",
        "surface": "#171D25",
        "sidebar": "#121821",
        "accent": "#6FCFB2",
        "secondary": "#A0DCCB",
        "button": "#276B59",
        "border": "#293640",
        "text": "#E5E7EB",
        "muted": "#A1AAB5",
        "input": "#1B2530",
        "highlight": "#42D3AA",
    },

    "Muted Purple": {
        "background": "#12121A",
        "surface": "#1C1B27",
        "sidebar": "#171622",
        "accent": "#A78BFA",
        "secondary": "#C4B5FD",
        "button": "#66519C",
        "border": "#343044",
        "text": "#E5E7EB",
        "muted": "#A6A2B5",
        "input": "#252333",
        "highlight": "#B9A2FF",
    },

    "Muted Blue": {
        "background": "#0E131B",
        "surface": "#18212D",
        "sidebar": "#131C27",
        "accent": "#82B4E8",
        "secondary": "#A9CBEA",
        "button": "#365F87",
        "border": "#2C3D50",
        "text": "#E5E7EB",
        "muted": "#A1AFBE",
        "input": "#202C3A",
        "highlight": "#8BC5F5",
    },

    "Muted Amber": {
        "background": "#15130F",
        "surface": "#211D17",
        "sidebar": "#1A1712",
        "accent": "#D6A66F",
        "secondary": "#E8C59B",
        "button": "#805A32",
        "border": "#403326",
        "text": "#E5E7EB",
        "muted": "#B5A796",
        "input": "#2A241B",
        "highlight": "#F0BD78",
    },
}


# ============================================================
# 2. LIGHT MODE PALETTES
# ============================================================

LIGHT_THEMES = {
    "Soft Lavender": {
        "background": "#F7F5FC",
        "surface": "#FFFFFF",
        "sidebar": "#F0ECF8",
        "accent": "#8154C7",
        "secondary": "#B18AE8",
        "button": "#8154C7",
        "border": "#E5DCEF",
        "text": "#29233A",
        "muted": "#777087",
        "input": "#FFFFFF",
        "highlight": "#8154C7",
    },

    "Mint Laboratory": {
        "background": "#F2FAF7",
        "surface": "#FFFFFF",
        "sidebar": "#E8F5EF",
        "accent": "#16866A",
        "secondary": "#53B99A",
        "button": "#16866A",
        "border": "#D5EAE1",
        "text": "#19372F",
        "muted": "#668078",
        "input": "#FFFFFF",
        "highlight": "#16866A",
    },

    "Warm Research": {
        "background": "#FFF8F1",
        "surface": "#FFFFFF",
        "sidebar": "#F9EFE4",
        "accent": "#D97736",
        "secondary": "#F0A45F",
        "button": "#C9672D",
        "border": "#F1DFCE",
        "text": "#463024",
        "muted": "#8C7565",
        "input": "#FFFFFF",
        "highlight": "#D97736",
    },

    "Clean Monochrome": {
        "background": "#F5F6F8",
        "surface": "#FFFFFF",
        "sidebar": "#ECEEF2",
        "accent": "#424B5A",
        "secondary": "#788392",
        "button": "#424B5A",
        "border": "#DEE2E8",
        "text": "#202630",
        "muted": "#747D89",
        "input": "#FFFFFF",
        "highlight": "#424B5A",
    },
}


# ============================================================
# 3. MAIN THEME FUNCTION
# ============================================================

def apply_theme():

    # Default appearance
    if "appearance_mode" not in st.session_state:
        st.session_state.appearance_mode = "Dark"

    st.sidebar.markdown("## Appearance")

    mode = st.sidebar.selectbox(
        "Display mode",
        ["Dark", "Light"],
        key="appearance_mode"
    )

    # Select palettes based on mode
    if mode == "Dark":
        available_themes = DARK_THEMES
        default_theme = "Muted Teal"
    else:
        available_themes = LIGHT_THEMES
        default_theme = "Soft Lavender"

    # Keep palette valid when switching modes
    if (
        "selected_palette" not in st.session_state
        or st.session_state.selected_palette not in available_themes
    ):
        st.session_state.selected_palette = default_theme

    selected_palette = st.sidebar.selectbox(
        "Colour palette",
        list(available_themes.keys()),
        key="selected_palette"
    )

    colors = available_themes[selected_palette]

    # Extract colours
    background = colors["background"]
    surface = colors["surface"]
    sidebar = colors["sidebar"]
    accent = colors["accent"]
    secondary = colors["secondary"]
    button = colors["button"]
    border = colors["border"]
    text = colors["text"]
    muted = colors["muted"]
    input_bg = colors["input"]
    highlight = colors["highlight"]

    # ========================================================
    # 4. GLOBAL STYLING
    # ========================================================

    st.markdown(f"""
    <style>

    /* GLOBAL BACKGROUND */

    .stApp {{
        background: {background};
        color: {text};
    }}

    .block-container {{
        max-width: 1450px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }}

    /* TYPOGRAPHY */

    h1, h2, h3, h4, h5, h6 {{
        color: {text} !important;
        font-weight: 700 !important;
    }}

    h2, h3 {{
        color: {accent} !important;
    }}

    p, label, li {{
        color: {text};
    }}

    .stCaption {{
        color: {muted} !important;
    }}

    /* SIDEBAR */

    section[data-testid="stSidebar"] {{
        background: {sidebar};
        border-right: 1px solid {border};
    }}

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {{
        color: {accent} !important;
    }}

    /* METRIC CARDS */

    div[data-testid="stMetric"] {{
        background: {surface};
        border: 1px solid {border};
        border-radius: 13px;
        padding: 17px;
        box-shadow: 0 3px 12px rgba(0, 0, 0, 0.08);
        transition: border-color 0.2s ease;
    }}

    div[data-testid="stMetric"]:hover {{
        border-color: {accent};
    }}

    div[data-testid="stMetricValue"] {{
        color: {text};
        font-weight: 700;
    }}

    div[data-testid="stMetricLabel"] {{
        color: {muted};
    }}

    /* BUTTONS */

    div.stButton > button,
    div.stDownloadButton > button {{
        background: {button};
        color: #FFFFFF;
        border: 1px solid {button};
        border-radius: 9px;
        font-weight: 600;
        min-height: 40px;
        transition: all 0.2s ease;
    }}

    div.stButton > button:hover,
    div.stDownloadButton > button:hover {{
        background: {highlight};
        border-color: {highlight};
        color: #111827;
    }}

    /* INPUTS */

    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    div[data-baseweb="textarea"] {{
        background: {input_bg};
        border-color: {border};
        border-radius: 8px;
    }}

    input, textarea {{
        color: {text} !important;
    }}

    /* SLIDERS */

    div[data-testid="stSlider"] {{
        padding-top: 5px;
        padding-bottom: 5px;
    }}

    div[data-testid="stSlider"] [role="slider"] {{
        background: {highlight};
        border-color: {highlight};
    }}

    /* TABS */

    button[data-baseweb="tab"] {{
        color: {muted};
        font-weight: 600;
    }}

    button[data-baseweb="tab"][aria-selected="true"] {{
        color: {accent};
    }}

    /* EXPANDERS */

    details {{
        background: {surface};
        border: 1px solid {border};
        border-radius: 10px;
    }}

    /* CONTAINERS */

    div[data-testid="stVerticalBlockBorderWrapper"] {{
        background: {surface};
        border: 1px solid {border};
        border-radius: 12px;
    }}

    /* TABLES */

    div[data-testid="stDataFrame"] {{
        border: 1px solid {border};
        border-radius: 10px;
        overflow: hidden;
    }}

    /* DIVIDERS */

    hr {{
        border-color: {border};
    }}

    /* SCROLLBAR */

    ::-webkit-scrollbar {{
        width: 8px;
    }}

    ::-webkit-scrollbar-thumb {{
        background: {secondary};
        border-radius: 10px;
    }}

    ::-webkit-scrollbar-track {{
        background: {background};
    }}

    </style>
    """, unsafe_allow_html=True)


# ============================================================
# 5. REUSABLE PAGE HEADER
# ============================================================

def page_header(title, description):

    st.title(title)
    st.caption(description)
    st.divider()
