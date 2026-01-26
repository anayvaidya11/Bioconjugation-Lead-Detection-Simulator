import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Bioconjugation Lead Detection Simulator",
    layout="wide"
)

# -----------------------------
# Sidebar: User Input
# -----------------------------
st.sidebar.title("Simulation Controls")

lead_ppb = st.sidebar.slider(
    "Lead Concentration (ppb)",
    min_value=0,
    max_value=500,
    value=50,
    step=5
)

# -----------------------------
# Helper Functions
# -----------------------------
def aggregation_strength(lead_ppb):
    return np.clip((lead_ppb / 500) ** 0.8, 0, 1)

def aggregation_to_color(strength):
    # Map strength to a color gradient from blue (low) to red (high)
    red = int(255 * (1 - strength))
    blue = int(255 * strength)
    green = int(40 * (1 - strength))
    return np.array([red, green, blue])

def draw_vial(color, size=120):
    img = np.ones((size, size, 3), dtype=np.uint8) * 255
    center = size // 2
    radius = size // 2 - 10

    for i in range(size):
        for j in range(size):
            d = np.sqrt((i-center)**2 + (j-center)**2)
            if d < radius:
                shade = 1 - 0.3 * (d / radius)
                noise = np.random.normal(0, 8, 3)
                pixel = color * shade + noise
                img[i, j] = np.clip(pixel, 0, 255)

    return img.astype(np.uint8)

def draw_reaction_scene(lead_ppb):
    strength = aggregation_strength(lead_ppb)

    fig, ax = plt.subplots(figsize=(5,5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")

    # Gold nanoparticles
    np.random.seed(1)
    for _ in range(12):
        x = 5 + np.random.normal(0, 2 * (1 - strength))
        y = 5 + np.random.normal(0, 2 * (1 - strength))
        ax.scatter(x, y, s=300, color="gold", edgecolors="black")
        ax.text(x, y - 0.6, "AuNP", fontsize=7, ha="center")

        # Aptamer (thiol)
        ax.plot([x, x], [y + 0.4, y + 1], color="black")
        ax.text(x, y + 1.1, "-SH Aptamer", fontsize=6, ha="center")

    # Lead ions
    n_lead = int(lead_ppb / 10)
    for _ in range(n_lead):
        lx = np.random.uniform(1, 9)
        ly = np.random.uniform(1, 9)
        ax.scatter(lx, ly, s=40, color="purple")
        ax.text(lx, ly - 0.3, "Pb²⁺", fontsize=6, ha="center")

    ax.set_title("Bioconjugation & Aggregation Reaction", fontsize=12)
    return fig

# -----------------------------
# Main Layout
# -----------------------------
st.title("AptiSense: Gold–Thiol Bioconjugation Lead Detection Simulator")

strength = aggregation_strength(lead_ppb)
color = aggregation_to_color(strength)
vial_img = draw_vial(color)

# Status logic with new category
if lead_ppb < 10:
    status = "CLEAN"
    st.success("Water Status: CLEAN (below WHO guideline)")
elif lead_ppb < 15:
    status = "BORDERLINE"
    st.warning("Water Status: BORDERLINE (10–15 ppb, above WHO but below EPA action level)")
elif lead_ppb < 100:
    status = "CONTAMINATED"
    st.error("Water Status: CONTAMINATED (≥ EPA action level of 15 ppb)") 
else:
    status = "SEVERELY CONTAMINATED"
    st.error("Water Status: SEVERELY CONTAMINATED (very high lead levels)")

# Layout columns
col1, col2, col3 = st.columns([1.2, 1.5, 1])

with col1:
    st.subheader("Molecular Components")
    st.markdown("""
    **Gold Nanoparticles (AuNP)**  
    **Thiolated DNA Aptamers (-SH)**  
    **Lead Ions (Pb²⁺)**  

    Aptamers bind Pb²⁺ selectively, inducing aggregation of AuNPs.
    """)

with col2:
    fig = draw_reaction_scene(lead_ppb)
    st.pyplot(fig)

with col3:
    st.subheader("Colorimetric Output")
    st.image(vial_img, caption="Simulated Sample Vial", use_column_width=True)
    st.markdown(f"""
    **Lead Concentration:** {lead_ppb} ppb  
    **Aggregation Index:** {strength:.2f}  
    **Status:** {status}
    """)

st.markdown("---")
st.caption(
    "This simulation models gold–thiol bioconjugation, lead-induced aptamer binding, "
    "nanoparticle aggregation, and plasmonic colorimetric response.\n\n"
    "WHO guideline for lead in drinking water is ~10 ppb, and the EPA action level is 15 ppb (action may be required when exceeded)."
)

