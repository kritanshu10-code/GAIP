"""
GAIP — Green Asset Intelligence Platform
Proof-of-Concept dashboard for NTPC Anta — Abheda Park Afforestation Project

Run with:  py -m streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="GAIP | Green Asset Intelligence Platform",
    page_icon="🌳",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# CONSTANTS — ABHEDA PARK DEMONSTRATION DATA
# (established demonstration values — do not silently alter)
# ============================================================
PROJECT_NAME = "Abheda Park Afforestation Project"
ORG_NAME = "NTPC Anta"

TREES_PLANTED = 5000
CURRENT_INVENTORY = 5468
INVENTORY_DIFFERENCE = CURRENT_INVENTORY - TREES_PLANTED  # +468
PLANTATION_AREA_HA = 20.86

AGB_T = 107.78          # Above-ground biomass (t)
BGB_T = 28.02            # Below-ground biomass (t)
TOTAL_BIOMASS_T = 135.80  # Total biomass (t)
CARBON_STOCK_T = 63.82    # Carbon stock (t C)
CO2E_T = 234.02            # CO2 equivalent (tCO2e)

DEFAULT_CARBON_FRACTION = 0.47   # carbon fraction of dry biomass
DEFAULT_BGB_AGB_RATIO = 0.26      # BGB / AGB ratio
CO2_CONVERSION_FACTOR = 44 / 12   # C -> CO2

EXPLANATION_OPTIONS = [
    "Not yet reviewed",
    "Natural regeneration / sprouting",
    "Additional plantation",
    "Replantation / replacement",
    "Duplicate records",
    "Inventory methodology difference",
    "Other / to be verified",
]

RECOMMENDED_FIELDS = [
    "Species", "Tree_Count", "Height_m", "DBH_cm", "Wood_Density",
    "AGB_t", "BGB_t", "Latitude", "Longitude", "Plot_ID",
]

# ============================================================
# SESSION STATE INITIALISATION
# ============================================================
def init_state():
    defaults = {
        "page": "Dashboard",
        "project_info": {
            "project_name": PROJECT_NAME,
            "plantation_year": 2019,
            "location": "Abheda Park, near NTPC Anta, Rajasthan",
            "plantation_area_ha": PLANTATION_AREA_HA,
            "trees_planted": TREES_PLANTED,
            "current_inventory": CURRENT_INVENTORY,
        },
        "uploaded_df": None,
        "assumptions": {
            "carbon_fraction": DEFAULT_CARBON_FRACTION,
            "bgb_agb_ratio": DEFAULT_BGB_AGB_RATIO,
        },
        "reconciliation_explanation": "Not yet reviewed",
        "reconciliation_notes": "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ============================================================
# GLOBAL STYLE
# ============================================================
st.markdown("""
<style>
    :root {
        --ntpc-blue: #0B3C5D;
        --ntpc-blue-light: #1B5E85;
        --leaf-green: #2E7D32;
        --leaf-green-light: #4CAF50;
        --bg-grey: #F4F6F8;
        --card-border: #E2E6EA;
    }

    .main {
        background-color: var(--bg-grey);
    }

    /* KPI cards */
    .kpi-card {
        background: #FFFFFF;
        border-radius: 14px;
        padding: 18px 20px;
        border: 1px solid var(--card-border);
        box-shadow: 0 2px 6px rgba(11,60,93,0.06);
        height: 100%;
    }
    .kpi-label {
        font-size: 13px;
        color: #5A6672;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.4px;
        margin-bottom: 6px;
    }
    .kpi-value {
        font-size: 28px;
        font-weight: 700;
        color: var(--ntpc-blue);
        line-height: 1.1;
    }
    .kpi-sub {
        font-size: 12px;
        color: #8A93A0;
        margin-top: 4px;
    }
    .kpi-warning .kpi-value {
        color: #C0392B;
    }
    .kpi-green .kpi-value {
        color: var(--leaf-green);
    }

    /* Section headers */
    .section-title {
        font-size: 20px;
        font-weight: 700;
        color: var(--ntpc-blue);
        margin-top: 6px;
        margin-bottom: 2px;
    }
    .section-sub {
        font-size: 13px;
        color: #6E7887;
        margin-bottom: 14px;
    }

    /* Badge / label chips */
    .chip {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.3px;
        text-transform: uppercase;
    }
    .chip-indicative {
        background: #FFF3CD;
        color: #8A6D00;
        border: 1px solid #FFE29A;
    }
    .chip-measured {
        background: #DDF4E4;
        color: #1E6B33;
        border: 1px solid #B7E6C4;
    }
    .chip-warning {
        background: #FBE2E1;
        color: #A5302A;
        border: 1px solid #F3B7B4;
    }
    .chip-future {
        background: #E4ECF7;
        color: #244B7A;
        border: 1px solid #C6D6EE;
    }

    .workflow-box {
        background: #FFFFFF;
        border: 1px solid var(--card-border);
        border-radius: 12px;
        padding: 16px 10px;
        text-align: center;
        font-weight: 700;
        color: var(--ntpc-blue);
        font-size: 14px;
    }

    .info-card {
        background: #FFFFFF;
        border: 1px solid var(--card-border);
        border-radius: 12px;
        padding: 16px 18px;
        margin-bottom: 10px;
    }

    .warning-card {
        background: #FDECEA;
        border: 1px solid #F4B8B3;
        border-radius: 12px;
        padding: 16px 18px;
        margin-bottom: 10px;
    }

    .footer-note {
        font-size: 11px;
        color: #9AA3AF;
        margin-top: 4px;
    }

    section[data-testid="stSidebar"] {
        background-color: #0B3C5D;
    }
    section[data-testid="stSidebar"] * {
        color: #EAF1F6 !important;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# HELPER FUNCTIONS
# ============================================================
def kpi_card(label, value, sub=None, style=""):
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    st.markdown(f"""
        <div class="kpi-card {style}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            {sub_html}
        </div>
    """, unsafe_allow_html=True)

def chip(text, kind="indicative"):
    return f'<span class="chip chip-{kind}">{text}</span>'

def section_header(title, subtitle=None):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="section-sub">{subtitle}</div>', unsafe_allow_html=True)

def calc_biomass_chain(agb, carbon_fraction, bgb_agb_ratio):
    """Recompute the chain from an AGB figure using editable assumptions."""
    bgb = agb * bgb_agb_ratio
    total_biomass = agb + bgb
    carbon = total_biomass * carbon_fraction
    co2e = carbon * CO2_CONVERSION_FACTOR
    return bgb, total_biomass, carbon, co2e

# ============================================================
# SIDEBAR NAVIGATION
# ============================================================
with st.sidebar:
    st.markdown("## 🌳 GAIP")
    st.caption("Green Asset Intelligence Platform")
    st.markdown("---")

    pages = {
        "🏠 Dashboard": "Dashboard",
        "🌱 1. Capture": "Capture",
        "🗂️ 2. Consolidate": "Consolidate",
        "📍 3. Monitor": "Monitor",
        "🧮 4. Calculate": "Calculate",
        "📊 5. Analyse": "Analyse",
    }
    choice = st.radio("Navigate", list(pages.keys()), label_visibility="collapsed",
                       index=list(pages.values()).index(st.session_state["page"])
                       if st.session_state["page"] in pages.values() else 0)
    st.session_state["page"] = pages[choice]

    st.markdown("---")
    st.markdown("##### Abheda Park | NTPC Anta")
    st.caption("GAIP Proof-of-Concept")
    st.caption(f"Session date: {datetime.now().strftime('%d %b %Y')}")

page = st.session_state["page"]

# ============================================================
# PAGE: DASHBOARD
# ============================================================
if page == "Dashboard":
    st.markdown("# GAIP | Green Asset Intelligence Platform")
    st.markdown(f"##### Carbon & Green Asset Performance Dashboard — {ORG_NAME} · Abheda Park")
    st.markdown(
        chip("Proof-of-Concept demonstration", "indicative") + "&nbsp;&nbsp;" +
        chip("Not a verified carbon credit", "warning"),
        unsafe_allow_html=True,
    )
    st.write("")

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        kpi_card("Trees Planted", f"{TREES_PLANTED:,}", "Original plantation record")
    with c2:
        kpi_card("Current Inventory", f"{CURRENT_INVENTORY:,}", "Working dataset count", style="kpi-warning")
    with c3:
        kpi_card("Plantation Area", f"{PLANTATION_AREA_HA} ha", "Recorded boundary area")
    with c4:
        kpi_card("Carbon Stock", f"{CARBON_STOCK_T} t C", "Indicative / modelled", style="kpi-green")
    with c5:
        kpi_card("CO₂ Equivalent", f"{CO2E_T} tCO₂e", "Indicative / modelled", style="kpi-green")
    with c6:
        kpi_card("Data Quality", "REVIEW REQUIRED", "Inventory reconciliation pending", style="kpi-warning")

    st.write("")
    st.markdown("""
        <div class="warning-card">
        ⚠ <b>DATA RECONCILIATION REQUIRED</b> — Current inventory (5,468) exceeds the original
        plantation record (5,000) by <b>+468 trees</b>. The cause has not yet been established.
        See the <b>2. Consolidate</b> page for reconciliation options.
        </div>
    """, unsafe_allow_html=True)

    st.write("")
    section_header("Green Asset Intelligence Workflow",
                    "How scattered plantation data becomes one traceable Green Asset record")

    steps = ["📥 CAPTURE", "🗂️ CONSOLIDATE", "📍 MONITOR", "🧮 CALCULATE", "📊 ANALYSE"]
    cols = st.columns([2, 0.4, 2, 0.4, 2, 0.4, 2, 0.4, 2])
    for i, step in enumerate(steps):
        with cols[i * 2]:
            st.markdown(f'<div class="workflow-box">{step}</div>', unsafe_allow_html=True)
        if i < len(steps) - 1:
            with cols[i * 2 + 1]:
                st.markdown('<div style="text-align:center; font-size:22px; padding-top:14px; color:#0B3C5D;">→</div>',
                             unsafe_allow_html=True)

    st.write("")
    st.write("")

    col_left, col_right = st.columns([1.3, 1])
    with col_left:
        section_header("The Innovation Story")
        st.markdown("""
        <div class="info-card">
        <b>Current approach:</b><br>
        "5,000 trees planted."
        <br><br>
        <b>GAIP approach:</b><br>
        5,000 trees → where are they? → how many survived? → how are they growing? →
        how much biomass exists? → how much carbon is stored? → how is the asset
        performing over time?
        <br><br>
        <b>Afforestation should not be measured only in number of trees.</b><br>
        Trees + Area + Location + Survival + Growth + Biomass + Carbon + Monitoring
        = <b>Green Asset</b>
        </div>
        """, unsafe_allow_html=True)

    with col_right:
        section_header("Green Asset Record — Abheda Park")
        st.markdown(f"""
        <div class="info-card">
        <b>Location:</b> {st.session_state['project_info']['location']}<br>
        <b>Tree inventory:</b> {CURRENT_INVENTORY:,} (vs {TREES_PLANTED:,} planted) {chip('review required','warning')}<br>
        <b>Plantation area:</b> {PLANTATION_AREA_HA} ha<br>
        <b>Biomass:</b> {TOTAL_BIOMASS_T} t {chip('modelled','indicative')}<br>
        <b>Carbon stock:</b> {CARBON_STOCK_T} t C {chip('modelled','indicative')}<br>
        <b>CO₂ equivalent:</b> {CO2E_T} tCO₂e {chip('modelled','indicative')}<br>
        <b>Monitoring status:</b> {chip('demonstration only','future')}
        </div>
        """, unsafe_allow_html=True)

    st.info("This is a proof-of-concept demonstration platform. It is not used to claim or issue "
            "verified carbon credits. All carbon figures are indicative / modelled demonstration values.")

# ============================================================
# PAGE: CAPTURE
# ============================================================
elif page == "Capture":
    st.markdown("## 🌱 1. Capture")
    section_header("Project & Plantation Details", "Enter or edit the core plantation record")

    with st.form("project_form"):
        c1, c2 = st.columns(2)
        with c1:
            project_name = st.text_input("Project name", st.session_state["project_info"]["project_name"])
            plantation_year = st.number_input("Plantation year", 1990, datetime.now().year,
                                               st.session_state["project_info"]["plantation_year"])
            location = st.text_input("Location", st.session_state["project_info"]["location"])
        with c2:
            plantation_area = st.number_input("Plantation area (ha)", 0.0, 100000.0,
                                               float(st.session_state["project_info"]["plantation_area_ha"]),
                                               step=0.01)
            trees_planted = st.number_input("Trees planted", 0, 10_000_000,
                                             int(st.session_state["project_info"]["trees_planted"]))
            current_inventory = st.number_input("Current inventory", 0, 10_000_000,
                                                 int(st.session_state["project_info"]["current_inventory"]))
        submitted = st.form_submit_button("Save project details")
        if submitted:
            st.session_state["project_info"] = {
                "project_name": project_name,
                "plantation_year": plantation_year,
                "location": location,
                "plantation_area_ha": plantation_area,
                "trees_planted": trees_planted,
                "current_inventory": current_inventory,
            }
            st.success("Project details saved for this session.")

    st.write("")
    section_header("Field / Inventory Data Upload",
                    "Upload CSV or Excel with tree-level or plot-level inventory data")

    st.markdown(f"**Recommended fields:** `{'`, `'.join(RECOMMENDED_FIELDS)}`")

    uploaded_file = st.file_uploader("Upload CSV or Excel file", type=["csv", "xlsx", "xls"])
    if uploaded_file is not None:
        try:
            if uploaded_file.name.endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)
            st.session_state["uploaded_df"] = df
            st.success(f"Loaded {len(df)} rows from {uploaded_file.name}.")
        except Exception as e:
            st.error(f"Could not read file: {e}")

    if st.session_state["uploaded_df"] is not None:
        st.markdown("**Editable inventory table**")
        edited_df = st.data_editor(
            st.session_state["uploaded_df"],
            num_rows="dynamic",
            use_container_width=True,
            key="data_editor_capture",
        )
        st.session_state["uploaded_df"] = edited_df

        missing_fields = [f for f in RECOMMENDED_FIELDS if f not in edited_df.columns]
        if missing_fields:
            st.warning("Field data incomplete — missing recommended columns: " + ", ".join(missing_fields))

        # check for missing values in key measurement fields
        for f in ["Height_m", "DBH_cm", "Latitude", "Longitude"]:
            if f in edited_df.columns and edited_df[f].isna().any():
                st.warning(f"Field data incomplete — some rows are missing **{f}**.")
    else:
        st.caption("No file uploaded yet. A sample_data.csv is provided with the application "
                   "for demonstration purposes — it is illustrative demo data, not asserted "
                   "Abheda Park field measurements, and can be replaced with real field records.")

# ============================================================
# PAGE: CONSOLIDATE
# ============================================================
elif page == "Consolidate":
    st.markdown("## 🗂️ 2. Consolidate")
    section_header("From Scattered Records to One Green Asset Dataset")

    cols = st.columns([2, 0.4, 2, 0.4, 2])
    with cols[0]:
        st.markdown('<div class="workflow-box">NTPC RECORDS</div>', unsafe_allow_html=True)
    with cols[1]:
        st.markdown('<div style="text-align:center; font-size:22px; padding-top:14px;">→</div>', unsafe_allow_html=True)
    with cols[2]:
        st.markdown('<div class="workflow-box">FOREST DEPARTMENT</div>', unsafe_allow_html=True)
    with cols[3]:
        st.markdown('<div style="text-align:center; font-size:22px; padding-top:14px;">→</div>', unsafe_allow_html=True)
    with cols[4]:
        st.markdown('<div class="workflow-box">FIELD MONITORING</div>', unsafe_allow_html=True)

    st.write("")
    st.markdown('<div style="text-align:center; font-size:22px; color:#0B3C5D;">↓</div>', unsafe_allow_html=True)
    st.markdown('<div class="workflow-box" style="max-width:420px; margin:0 auto;">ONE STANDARD GREEN ASSET DATASET</div>',
                 unsafe_allow_html=True)

    st.write("")
    st.write("")
    section_header("Inventory Reconciliation — Abheda Park")

    r1, r2, r3 = st.columns(3)
    with r1:
        kpi_card("Original Plantation", f"{TREES_PLANTED:,}")
    with r2:
        kpi_card("Current Inventory", f"{CURRENT_INVENTORY:,}")
    with r3:
        kpi_card("Difference", f"+{INVENTORY_DIFFERENCE}", style="kpi-warning")

    st.markdown(f"""
        <div class="warning-card">
        ⚠ <b>DATA RECONCILIATION REQUIRED</b><br>
        Current inventory exceeds the original plantation record by <b>{INVENTORY_DIFFERENCE} trees</b>.
        The cause has not yet been established. This difference is <b>not</b> automatically labelled
        as additional plantation or natural regeneration.
        </div>
    """, unsafe_allow_html=True)

    st.markdown("**Possible explanation (to be confirmed during field verification):**")
    explanation = st.selectbox("Select a working hypothesis for the +468 difference",
                                EXPLANATION_OPTIONS,
                                index=EXPLANATION_OPTIONS.index(st.session_state["reconciliation_explanation"]))
    st.session_state["reconciliation_explanation"] = explanation
    notes = st.text_area("Verification notes (optional)", st.session_state["reconciliation_notes"])
    st.session_state["reconciliation_notes"] = notes
    st.caption("This selection records a working hypothesis only. It does not confirm the cause "
               "of the inventory difference — that requires field verification.")

    st.write("")
    section_header("Uploaded Field Data Status")
    if st.session_state["uploaded_df"] is not None:
        df = st.session_state["uploaded_df"]
        st.success(f"Consolidated {len(df)} uploaded records into the working Green Asset dataset.")
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No field-level data has been uploaded yet. Go to **1. Capture** to upload "
                "CSV/Excel inventory data.")

# ============================================================
# PAGE: MONITOR
# ============================================================
elif page == "Monitor":
    st.markdown("## 📍 3. Monitor")
    section_header("Connecting the Carbon Calculation to the Physical Plantation")

    has_gps = False
    df = st.session_state["uploaded_df"]
    if df is not None and "Latitude" in df.columns and "Longitude" in df.columns:
        coords = df.dropna(subset=["Latitude", "Longitude"])
        if len(coords) > 0:
            has_gps = True

    if has_gps:
        st.success(f"Displaying {len(coords)} uploaded GPS points from field data.")
        map_df = coords.rename(columns={"Latitude": "lat", "Longitude": "lon"})
        st.map(map_df[["lat", "lon"]], size=20)
    else:
        st.markdown(chip("GIS layer — demonstration only", "future"), unsafe_allow_html=True)
        st.caption("Actual Abheda Park GPS coordinates are not available in the current dataset. "
                   "The map below uses illustrative demonstration points and does not represent "
                   "real plantation coordinates.")
        rng = np.random.default_rng(42)
        base_lat, base_lon = 24.83, 76.35  # approximate NTPC Anta / Baran district region, illustrative only
        demo_points = pd.DataFrame({
            "lat": base_lat + rng.normal(0, 0.004, 40),
            "lon": base_lon + rng.normal(0, 0.004, 40),
        })
        st.map(demo_points, size=15)

    st.write("")
    c1, c2 = st.columns(2)
    with c1:
        section_header("Plantation Boundary & Plots")
        st.markdown(f"""
        <div class="info-card">
        <b>Plantation area:</b> {PLANTATION_AREA_HA} ha<br>
        <b>Plantation boundary:</b> {chip('demonstration only', 'future')}<br>
        <b>Monitoring plots:</b> {chip('pending field data', 'indicative')}<br>
        <b>Plantation sites:</b> Abheda Park, {ORG_NAME}
        </div>
        """, unsafe_allow_html=True)
    with c2:
        section_header("Monitoring Roadmap")
        st.markdown("""
        <div class="info-card">
        GPS + GIS + field photographs + remote sensing<br>
        ↓<br>
        Verified plantation existence<br>
        ↓<br>
        Traceable Green Asset
        </div>
        """, unsafe_allow_html=True)

    st.info("Monitoring status is illustrative. Full GIS/remote-sensing integration is a future "
            "GAIP capability, not part of this V1 proof-of-concept.")

# ============================================================
# PAGE: CALCULATE
# ============================================================
elif page == "Calculate":
    st.markdown("## 🧮 4. Calculate")
    section_header("Biomass, Carbon Stock & CO₂ Equivalent — Abheda Park",
                    "Indicative / modelled demonstration values")

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        kpi_card("Above-ground Biomass", f"{AGB_T} t", style="kpi-green")
    with c2:
        kpi_card("Below-ground Biomass", f"{BGB_T} t", style="kpi-green")
    with c3:
        kpi_card("Total Biomass", f"{TOTAL_BIOMASS_T} t", style="kpi-green")
    with c4:
        kpi_card("Carbon Stock", f"{CARBON_STOCK_T} t C", style="kpi-green")
    with c5:
        kpi_card("CO₂ Equivalent", f"{CO2E_T} tCO₂e", style="kpi-green")

    st.markdown(chip("Indicative / modelled demonstration value", "indicative"), unsafe_allow_html=True)

    st.write("")
    with st.expander("🔍 How was this calculated? — View Calculation Methodology"):
        st.markdown("""
        **Calculation chain**

        Tree Inventory → Biomass Estimation → Above-ground Biomass (AGB) + Below-ground
        Biomass (BGB) → Total Biomass → Carbon Stock → CO₂ Equivalent
        """)
        m1, m2 = st.columns(2)
        with m1:
            st.markdown(f"""
            <div class="info-card">
            <b>MEASURED / SOURCE DATA</b> {chip('measured','measured')}<br><br>
            Tree inventory: {CURRENT_INVENTORY:,} trees<br>
            Plantation area: {PLANTATION_AREA_HA} ha
            </div>
            """, unsafe_allow_html=True)
        with m2:
            st.markdown(f"""
            <div class="info-card">
            <b>MODELLED / CALCULATED DATA</b> {chip('modelled','indicative')}<br><br>
            AGB, BGB, total biomass, carbon stock and CO₂e are all modelled outputs,
            not direct field measurements.
            </div>
            """, unsafe_allow_html=True)

        st.markdown("**Editable assumptions**")
        a1, a2 = st.columns(2)
        with a1:
            carbon_fraction = st.slider("Carbon fraction of dry biomass", 0.40, 0.55,
                                         float(st.session_state["assumptions"]["carbon_fraction"]), 0.01)
        with a2:
            bgb_ratio = st.slider("BGB / AGB ratio", 0.15, 0.40,
                                   float(st.session_state["assumptions"]["bgb_agb_ratio"]), 0.01)
        st.session_state["assumptions"] = {"carbon_fraction": carbon_fraction, "bgb_agb_ratio": bgb_ratio}

        st.caption(f"CO₂ conversion factor: Carbon × 44/12 = {CO2_CONVERSION_FACTOR:.4f}")

        recalced_bgb, recalced_total, recalced_carbon, recalced_co2e = calc_biomass_chain(
            AGB_T, carbon_fraction, bgb_ratio
        )

        st.markdown("**Recalculated with current assumptions (illustrative / modelled):**")
        rc1, rc2, rc3, rc4 = st.columns(4)
        with rc1:
            kpi_card("BGB (recalc)", f"{recalced_bgb:.2f} t")
        with rc2:
            kpi_card("Total Biomass (recalc)", f"{recalced_total:.2f} t")
        with rc3:
            kpi_card("Carbon Stock (recalc)", f"{recalced_carbon:.2f} t C")
        with rc4:
            kpi_card("CO₂e (recalc)", f"{recalced_co2e:.2f} tCO₂e")

        st.caption("Note: the headline dashboard figures (63.82 t C / 234.02 tCO₂e) reflect the "
                   "established demonstration calculation. Adjusting sliders here recalculates "
                   "an illustrative alternative pathway using the same AGB input, and does not "
                   "overwrite the official demonstration figures.")

    st.write("")
    section_header("Carbon Performance Projection", "Illustrative projection — not measured values")
    st.caption("As plantation age increases, biomass accumulation increases. Greater biomass "
               "results in greater carbon stored in the vegetation, increasing the associated "
               "CO₂ equivalent.")

    years = np.arange(0, 21)
    # Illustrative smooth growth curve anchored so that current age approx. matches current CO2e
    plantation_age = max(datetime.now().year - st.session_state["project_info"]["plantation_year"], 1)
    growth_curve = CO2E_T * (1 - np.exp(-years / 8)) / (1 - np.exp(-plantation_age / 8)) if plantation_age > 0 else years
    growth_curve = np.clip(growth_curve, 0, None)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=years, y=growth_curve, mode="lines",
                              line=dict(color="#2E7D32", width=3),
                              fill="tozeroy", fillcolor="rgba(46,125,50,0.12)",
                              name="Illustrative CO₂e projection"))
    fig.add_trace(go.Scatter(x=[plantation_age], y=[CO2E_T], mode="markers+text",
                              marker=dict(color="#0B3C5D", size=12),
                              text=["Current"], textposition="top center",
                              name="Current demonstration value"))
    fig.update_layout(
        xaxis_title="Plantation age (years)",
        yaxis_title="CO₂ equivalent (tCO₂e) — illustrative",
        height=380,
        margin=dict(l=10, r=10, t=30, b=10),
        plot_bgcolor="white",
        showlegend=True,
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Illustrative projection only. Younger plantations show lower biomass; older "
               "trees generally accumulate more biomass. Future values are not measured data.")

# ============================================================
# PAGE: ANALYSE
# ============================================================
elif page == "Analyse":
    st.markdown("## 📊 5. Analyse")

    section_header("Green Asset Composition", "Species distribution")
    df = st.session_state["uploaded_df"]
    species_available = (df is not None and "Species" in df.columns and "Tree_Count" in df.columns
                          and df["Tree_Count"].notna().any())

    c1, c2 = st.columns([1.3, 1])
    with c1:
        if species_available:
            species_summary = df.groupby("Species")["Tree_Count"].sum().reset_index()
            fig = px.pie(species_summary, names="Species", values="Tree_Count", hole=0.5,
                         color_discrete_sequence=px.colors.sequential.Greens_r)
            fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=350)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.markdown("""
            <div class="info-card" style="text-align:center; padding:40px;">
            <b>Data unavailable</b><br>
            <span style="color:#8A93A0;">Species-level counts are not present in the current
            dataset. Upload field data with <code>Species</code> and <code>Tree_Count</code>
            columns on the Capture page to populate this chart.</span>
            </div>
            """, unsafe_allow_html=True)

    with c2:
        section_header("Green Asset Health Score", "Illustrative score")
        components = {
            "Survival / Inventory (30%)": "Pending field data" if not species_available else "Partial data",
            "Growth (25%)": "Pending field data",
            "Canopy (20%)": "Pending field data",
            "Carbon Performance (15%)": "Modelled (indicative)",
            "Monitoring Compliance (10%)": "Pending field data",
        }
        rows = "".join([f"<tr><td style='padding:4px 0;'>{k}</td>"
                         f"<td style='text-align:right; color:#8A93A0;'>{v}</td></tr>"
                         for k, v in components.items()])
        st.markdown(f"""
        <div class="info-card">
        <table style="width:100%; font-size:13px;">{rows}</table>
        <br>{chip('Illustrative score — pending field data', 'indicative')}
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    section_header("Key Metrics Summary")
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        kpi_card("Carbon Stock", f"{CARBON_STOCK_T} t C", style="kpi-green")
    with m2:
        kpi_card("CO₂ Equivalent", f"{CO2E_T} tCO₂e", style="kpi-green")
    with m3:
        kpi_card("Plantation Area", f"{PLANTATION_AREA_HA} ha")
    with m4:
        kpi_card("Inventory vs Planted", f"+{INVENTORY_DIFFERENCE}", style="kpi-warning")

    st.write("")
    p1, p2 = st.columns(2)
    with p1:
        section_header("Planted vs Current Inventory")
        fig2 = go.Figure(go.Bar(
            x=["Trees Planted", "Current Inventory"],
            y=[TREES_PLANTED, CURRENT_INVENTORY],
            marker_color=["#0B3C5D", "#C0392B"],
            text=[f"{TREES_PLANTED:,}", f"{CURRENT_INVENTORY:,}"],
            textposition="outside",
        ))
        fig2.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="white")
        st.plotly_chart(fig2, use_container_width=True)
    with p2:
        section_header("Biomass Breakdown")
        fig3 = go.Figure(go.Bar(
            x=["Above-ground", "Below-ground"],
            y=[AGB_T, BGB_T],
            marker_color=["#2E7D32", "#4CAF50"],
            text=[f"{AGB_T} t", f"{BGB_T} t"],
            textposition="outside",
        ))
        fig3.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="white")
        st.plotly_chart(fig3, use_container_width=True)

    st.write("")
    section_header("Executive Insights")
    st.markdown(f"""
    <div class="info-card">
    <ol style="line-height:1.9;">
    <li>Abheda Park currently represents a {TREES_PLANTED:,}-tree plantation asset.</li>
    <li>Current inventory contains {CURRENT_INVENTORY:,} trees and requires reconciliation
        with the original plantation record (working hypothesis on file:
        <i>{st.session_state['reconciliation_explanation']}</i>).</li>
    <li>The demonstration model estimates {CARBON_STOCK_T} t C of carbon stock.</li>
    <li>This corresponds to {CO2E_T} tCO₂e on an equivalent basis.</li>
    <li>Continued growth and monitoring can improve the accuracy of future carbon-stock
        estimates.</li>
    </ol>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    section_header("Future GAIP Capabilities")
    fc1, fc2, fc3, fc4 = st.columns(4)
    future_caps = ["GIS Monitoring", "Remote Sensing", "Automated Field Data", "ESG Reporting",
                    "Carbon Accounting", "Performance Benchmarking", "Carbon Market Readiness",
                    "Enterprise-wide NTPC Scaling"]
    for i, cap in enumerate(future_caps):
        with [fc1, fc2, fc3, fc4][i % 4]:
            st.markdown(f'<div class="workflow-box" style="margin-bottom:10px;">{cap}</div>',
                         unsafe_allow_html=True)
    st.caption("These are future GAIP capabilities and are not necessarily implemented in this V1 "
               "proof-of-concept.")

    st.info("Reminder: all carbon and CO₂e figures on this page are indicative / modelled "
            "demonstration values and are not verified carbon credits.")
