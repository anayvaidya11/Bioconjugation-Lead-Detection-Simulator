import streamlit as st
import numpy as np

st.set_page_config(
    page_title="Bioconjugation Lead Detection Simulator",
    layout="wide"
)

# -----------------------------
# Sidebar
# -----------------------------
st.sidebar.title("Simulation Controls")

lead_ppb = st.sidebar.slider(
    "Lead Concentration (ppb)",
    min_value=5,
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
    red = int(255 * (1 - strength))
    blue = int(255 * strength)
    green = int(40 * (1 - strength))
    return np.array([red, green, blue])

def draw_vial(color, size=140):
    img = np.ones((size, size, 3), dtype=np.uint8) * 255
    center = size // 2
    radius = size // 2 - 12

    for i in range(size):
        for j in range(size):
            d = np.sqrt((i-center)**2 + (j-center)**2)
            if d < radius:
                shade = 1 - 0.35 * (d / radius)
                noise = np.random.normal(0, 6, 3)
                pixel = color * shade + noise
                img[i, j] = np.clip(pixel, 0, 255)

    return img

def draw_reaction_scene_np(lead_ppb, size=420):
    img = np.ones((size, size, 3), dtype=np.uint8) * 255
    strength = aggregation_strength(lead_ppb)

    rng = np.random.default_rng(1)
    center = size // 2

    # Gold nanoparticles
    for _ in range(12):
        spread = int(120 * (1 - strength))
        x = center + rng.integers(-spread, spread)
        y = center + rng.integers(-spread, spread)

        rr, cc = np.ogrid[:size, :size]
        mask = (rr - y)**2 + (cc - x)**2 < 18**2
        img[mask] = [212, 175, 55]  # gold color

    # Lead ions
    for _ in range(int(lead_ppb / 10)):
        x = rng.integers(40, size-40)
        y = rng.integers(40, size-40)
        img[y-3:y+3, x-3:x+3] = [150, 50, 150]  # purple Pb²⁺

    return img

# -----------------------------
# Main Layout
# -----------------------------
st.title("AptiSense: Gold–Thiol Bioconjugation Lead Detection Simulator")

strength = aggregation_strength(lead_ppb)
color = aggregation_to_color(strength)

vial_img = draw_vial(color)
reaction_img = draw_reaction_scene_np(lead_ppb)

# Status
if lead_ppb < 15:
    status = "CLEAN"
    st.success("Water Status: CLEAN")
elif lead_ppb < 50:
    status = "BORDERLINE"
    st.warning("Water Status: BORDERLINE")
else:
    status = "CONTAMINATED"
    st.error("Water Status: CONTAMINATED")

col1, col2, col3 = st.columns([1.2, 1.5, 1])

with col1:
    st.subheader("Molecular Components")
    st.markdown("""
    **Gold Nanoparticles (AuNP)**  
    **Thiolated DNA Aptamers (-SH)**  
    **Lead Ions (Pb²⁺)**  

    Pb²⁺ binding induces AuNP aggregation, producing a colorimetric shift.
    """)

with col2:
    st.subheader("Bioconjugation & Aggregation")
    st.image(reaction_img, use_column_width=True)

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
    "Simulation of gold–thiol bioconjugation, aptamer-mediated Pb²⁺ binding, "
    "nanoparticle aggregation, and plasmonic colorimetric response."
)
