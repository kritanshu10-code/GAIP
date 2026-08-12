"""
GAIP — Green Asset Intelligence Platform
Dashboard for NTPC Anta — Abheda Park Afforestation Project

Run with:  py -m streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import os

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
# LOAD SOURCE DATA (Abheda Park workbook)
# ============================================================
DATA_FILE = os.path.join(os.path.dirname(__file__), "abheda_data.xlsx")

@st.cache_data
def load_workbook(path):
    sheets = pd.read_excel(path, sheet_name=None)
    return sheets

workbook = None
if os.path.exists(DATA_FILE):
    try:
        workbook = load_workbook(DATA_FILE)
    except Exception:
        workbook = None

# ---- fallback constants (used only if the workbook can't be read) ----
FALLBACK = dict(
    TREES_PLANTED=5000, CURRENT_INVENTORY=5468, PLANTATION_AREA_HA=20.86,
    AGB_T=107.78, BGB_T=28.02, TOTAL_BIOMASS_T=135.80,
    CARBON_STOCK_T=63.82, CO2E_T=234.02,
)

if workbook is not None:
    key_result = dict(zip(workbook["Key_Result"]["Parameter"], workbook["Key_Result"]["Value"]))
    TREES_PLANTED = 5000  # original plantation record (not in workbook — sourced from project brief)
    CURRENT_INVENTORY = int(key_result["Total trees"])
    PLANTATION_AREA_HA = round(float(key_result["Total area (ha)"]), 2)
    AGB_T = round(float(key_result["Above-ground biomass (t)"]), 2)
    BGB_T = round(float(key_result["Below-ground biomass (t)"]), 2)
    TOTAL_BIOMASS_T = round(float(key_result["Total biomass (t)"]), 2)
    CARBON_STOCK_T = round(float(key_result["Carbon stock (t C)"]), 2)
    CO2E_T = round(float(key_result["CO2e stock (t CO2e)"]), 2)
    CO2E_PER_HA = round(float(key_result["CO2e stock (t/ha)"]), 2)
    species_df = workbook["Species_Data"].copy()
    block_summary_df = workbook["Block_Summary"].copy()
    carbon_summary_df = workbook["Carbon_Summary"].copy()
    methodology_df = workbook["Methodology_Notes"].copy()
else:
    TREES_PLANTED = FALLBACK["TREES_PLANTED"]
    CURRENT_INVENTORY = FALLBACK["CURRENT_INVENTORY"]
    PLANTATION_AREA_HA = FALLBACK["PLANTATION_AREA_HA"]
    AGB_T = FALLBACK["AGB_T"]
    BGB_T = FALLBACK["BGB_T"]
    TOTAL_BIOMASS_T = FALLBACK["TOTAL_BIOMASS_T"]
    CARBON_STOCK_T = FALLBACK["CARBON_STOCK_T"]
    CO2E_T = FALLBACK["CO2E_T"]
    CO2E_PER_HA = round(CO2E_T / PLANTATION_AREA_HA, 2)
    species_df = None
    block_summary_df = None
    carbon_summary_df = None
    methodology_df = None

INVENTORY_DIFFERENCE = CURRENT_INVENTORY - TREES_PLANTED

PROJECT_NAME = "Abheda Park Afforestation Project"
ORG_NAME = "NTPC Anta"

DEFAULT_CARBON_FRACTION = 0.47
DEFAULT_BGB_AGB_RATIO = 0.26
CO2_CONVERSION_FACTOR = 44 / 12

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
# SESSION STATE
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
# STYLE
# ============================================================
st.markdown("""
<style>
    :root {
        --ntpc-blue: #0B3C5D;
        --leaf-green: #2E7D32;
        --leaf-green-light: #4CAF50;
        --bg-grey: #F4F6F8;
        --card-border: #E2E6EA;
    }
    .main { background-color: var(--bg-grey); }

    .kpi-card {
        background: #FFFFFF;
        border-radius: 14px;
        padding: 18px 20px;
        border: 1px solid var(--card-border);
        box-shadow: 0 2px 6px rgba(11,60,93,0.06);
        height: 100%;
    }
    .kpi-label {
        font-size: 13px; color: #5A6672; font-weight: 600;
        text-transform: uppercase; letter-spacing: 0.4px; margin-bottom: 6px;
    }
    .kpi-value { font-size: 28px; font-weight: 700; color: var(--ntpc-blue); line-height: 1.1; }
    .kpi-sub { font-size: 12px; color: #8A93A0; margin-top: 4px; }
    .kpi-accent .kpi-value { color: var(--leaf-green); }

    .section-title { font-size: 20px; font-weight: 700; color: var(--ntpc-blue); margin-top: 6px; margin-bottom: 2px; }
    .section-sub { font-size: 13px; color: #6E7887; margin-bottom: 14px; }

    .workflow-box {
        background: #FFFFFF; border: 1px solid var(--card-border); border-radius: 12px;
        padding: 16px 10px; text-align: center; font-weight: 700; color: var(--ntpc-blue); font-size: 14px;
    }
    .info-card {
        background: #FFFFFF; border: 1px solid var(--card-border); border-radius: 12px;
        padding: 16px 18px; margin-bottom: 10px;
    }
    .note-line {
        font-size: 12px; color: #97A1AC; margin-top: 6px; margin-bottom: 6px;
    }
    .flag-card {
        background: #FBF7EF; border: 1px solid #EFE2C8; border-radius: 12px;
        padding: 14px 18px; margin-bottom: 10px; font-size: 14px; color: #6B5A2E;
    }

    section[data-testid="stSidebar"] { background-color: #0B3C5D; }
    section[data-testid="stSidebar"] * { color: #EAF1F6 !important; }
</style>
""", unsafe_allow_html=True)

# ============================================================
# HELPERS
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

def section_header(title, subtitle=None):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="section-sub">{subtitle}</div>', unsafe_allow_html=True)

def note(text):
    st.markdown(f'<div class="note-line">{text}</div>', unsafe_allow_html=True)

def calc_biomass_chain(agb, carbon_fraction, bgb_agb_ratio):
    bgb = agb * bgb_agb_ratio
    total_biomass = agb + bgb
    carbon = total_biomass * carbon_fraction
    co2e = carbon * CO2_CONVERSION_FACTOR
    return bgb, total_biomass, carbon, co2e

@st.cache_data
def species_aggregate(df):
    agg = df.groupby("Botanical name", as_index=False)["Tree count"].sum()
    agg = agg.sort_values("Tree count", ascending=False)
    return agg

# ============================================================
# SIDEBAR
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
# DASHBOARD
# ============================================================
if page == "Dashboard":
    st.markdown("# GAIP | Green Asset Intelligence Platform")
    st.markdown(f"##### Carbon & Green Asset Performance Dashboard — {ORG_NAME} · Abheda Park")
    st.write("")

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        kpi_card("Trees Planted", f"{TREES_PLANTED:,}", "Original plantation record")
    with c2:
        kpi_card("Current Inventory", f"{CURRENT_INVENTORY:,}", "Working dataset count")
    with c3:
        kpi_card("Plantation Area", f"{PLANTATION_AREA_HA} ha", "Blocks A, B, C combined")
    with c4:
        kpi_card("Carbon Stock", f"{CARBON_STOCK_T} t C", style="kpi-accent")
    with c5:
        kpi_card("CO₂ Equivalent", f"{CO2E_T} tCO₂e", style="kpi-accent")
    with c6:
        kpi_card("CO₂e Intensity", f"{CO2E_PER_HA} t/ha", "Per hectare")

    st.write("")
    st.markdown(f"""
        <div class="flag-card">
        📋 <b>Inventory reconciliation</b> — current inventory ({CURRENT_INVENTORY:,}) is
        {INVENTORY_DIFFERENCE:+,} against the original plantation record ({TREES_PLANTED:,}).
        See <b>2. Consolidate</b> for the reconciliation review.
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
        <b>Tree inventory:</b> {CURRENT_INVENTORY:,} (vs {TREES_PLANTED:,} planted)<br>
        <b>Plantation area:</b> {PLANTATION_AREA_HA} ha<br>
        <b>Biomass:</b> {TOTAL_BIOMASS_T} t<br>
        <b>Carbon stock:</b> {CARBON_STOCK_T} t C<br>
        <b>CO₂ equivalent:</b> {CO2E_T} tCO₂e<br>
        <b>Monitoring status:</b> In progress
        </div>
        """, unsafe_allow_html=True)

    note("Figures are modelled from Forest Department inventory and block-level height/DBH data. "
         "See 4. Calculate → Methodology for the full calculation basis.")

# ============================================================
# CAPTURE
# ============================================================
elif page == "Capture":
    st.markdown("## 🌱 1. Capture")
    section_header("Project & Plantation Details")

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
                "project_name": project_name, "plantation_year": plantation_year,
                "location": location, "plantation_area_ha": plantation_area,
                "trees_planted": trees_planted, "current_inventory": current_inventory,
            }
            st.success("Project details saved for this session.")

    st.write("")
    section_header("Source Inventory — Abheda Park (Blocks A, B, C)")
    if species_df is not None:
        st.dataframe(species_df, use_container_width=True, height=320)
        note("Loaded from the Forest Department species inventory (abheda_data.xlsx). "
             "DBH is a modelled proxy derived from average height — see 4. Calculate → Methodology.")
    else:
        st.warning("Source workbook not found. Place abheda_data.xlsx alongside app.py, or upload data below.")

    st.write("")
    section_header("Additional Field Data Upload",
                    "Upload supplementary CSV or Excel (e.g. GPS points, plot-level detail)")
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
        st.markdown("**Editable table**")
        edited_df = st.data_editor(st.session_state["uploaded_df"], num_rows="dynamic",
                                    use_container_width=True, key="data_editor_capture")
        st.session_state["uploaded_df"] = edited_df
        missing_fields = [f for f in RECOMMENDED_FIELDS if f not in edited_df.columns]
        if missing_fields:
            st.info("Not present in this upload: " + ", ".join(missing_fields))
        for f in ["Height_m", "DBH_cm", "Latitude", "Longitude"]:
            if f in edited_df.columns and edited_df[f].isna().any():
                st.info(f"Some rows are missing **{f}**.")

# ============================================================
# CONSOLIDATE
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
    section_header("Block-Level Summary")
    if block_summary_df is not None:
        st.dataframe(block_summary_df, use_container_width=True)

    st.write("")
    section_header("Inventory Reconciliation")
    r1, r2, r3 = st.columns(3)
    with r1:
        kpi_card("Original Plantation", f"{TREES_PLANTED:,}")
    with r2:
        kpi_card("Current Inventory", f"{CURRENT_INVENTORY:,}")
    with r3:
        kpi_card("Difference", f"{INVENTORY_DIFFERENCE:+,}")

    st.markdown(f"""
        <div class="flag-card">
        📋 <b>Reconciliation required</b> — current inventory exceeds the original plantation
        record by {INVENTORY_DIFFERENCE:,} trees. The cause has not yet been established and is
        not automatically attributed to regeneration or new plantation.
        </div>
    """, unsafe_allow_html=True)

    explanation = st.selectbox("Working hypothesis for the difference (pending verification)",
                                EXPLANATION_OPTIONS,
                                index=EXPLANATION_OPTIONS.index(st.session_state["reconciliation_explanation"]))
    st.session_state["reconciliation_explanation"] = explanation
    notes_txt = st.text_area("Verification notes (optional)", st.session_state["reconciliation_notes"])
    st.session_state["reconciliation_notes"] = notes_txt

    st.write("")
    section_header("Additional Uploaded Field Data")
    if st.session_state["uploaded_df"] is not None:
        df = st.session_state["uploaded_df"]
        st.success(f"Consolidated {len(df)} uploaded records into the working dataset.")
        st.dataframe(df, use_container_width=True)
    else:
        st.caption("No supplementary field data uploaded. Go to 1. Capture to add it.")

# ============================================================
# MONITOR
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
        st.caption("Plot-level GPS points have not been uploaded yet. The map below is an "
                   "illustrative GIS layer, not measured plantation coordinates.")
        rng = np.random.default_rng(42)
        base_lat, base_lon = 24.83, 76.35
        demo_points = pd.DataFrame({
            "lat": base_lat + rng.normal(0, 0.004, 40),
            "lon": base_lon + rng.normal(0, 0.004, 40),
        })
        st.map(demo_points, size=15)

    st.write("")
    c1, c2 = st.columns(2)
    with c1:
        section_header("Plantation Boundary & Blocks")
        block_txt = ""
        if block_summary_df is not None:
            for _, r in block_summary_df.iterrows():
                block_txt += f"Block {r['Block']}: {int(r['Trees']):,} trees, {r['Area_ha']} ha<br>"
        st.markdown(f"""
        <div class="info-card">
        <b>Plantation area:</b> {PLANTATION_AREA_HA} ha<br>
        {block_txt}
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

    note("Full GIS / remote-sensing integration is a future GAIP capability, not part of this V1.")

# ============================================================
# CALCULATE
# ============================================================
elif page == "Calculate":
    st.markdown("## 🧮 4. Calculate")
    section_header("Biomass, Carbon Stock & CO₂ Equivalent — Abheda Park")

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        kpi_card("Above-ground Biomass", f"{AGB_T} t", style="kpi-accent")
    with c2:
        kpi_card("Below-ground Biomass", f"{BGB_T} t", style="kpi-accent")
    with c3:
        kpi_card("Total Biomass", f"{TOTAL_BIOMASS_T} t", style="kpi-accent")
    with c4:
        kpi_card("Carbon Stock", f"{CARBON_STOCK_T} t C", style="kpi-accent")
    with c5:
        kpi_card("CO₂ Equivalent", f"{CO2E_T} tCO₂e", style="kpi-accent")

    if carbon_summary_df is not None:
        st.write("")
        section_header("Block-Level Carbon Contribution")
        st.dataframe(carbon_summary_df, use_container_width=True)

    st.write("")
    with st.expander("🔍 How was this calculated? — Methodology"):
        st.markdown("""
        **Calculation chain**

        Tree Inventory → Biomass Estimation → Above-ground Biomass (AGB) + Below-ground
        Biomass (BGB) → Total Biomass → Carbon Stock → CO₂ Equivalent
        """)

        if methodology_df is not None:
            st.markdown("**Source methodology notes**")
            for _, row in methodology_df.iterrows():
                st.markdown(f"- **{row.iloc[0]}:** {row.iloc[1]}")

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
        st.markdown("**Recalculated with adjusted assumptions:**")
        rc1, rc2, rc3, rc4 = st.columns(4)
        with rc1:
            kpi_card("BGB (recalc)", f"{recalced_bgb:.2f} t")
        with rc2:
            kpi_card("Total Biomass (recalc)", f"{recalced_total:.2f} t")
        with rc3:
            kpi_card("Carbon Stock (recalc)", f"{recalced_carbon:.2f} t C")
        with rc4:
            kpi_card("CO₂e (recalc)", f"{recalced_co2e:.2f} tCO₂e")
        note("Headline dashboard figures reflect the source workbook calculation. Sliders above "
             "recalculate an alternative pathway for sensitivity testing only.")

    st.write("")
    section_header("Carbon Performance Projection", "Illustrative growth projection")
    st.caption("As plantation age increases, biomass accumulation increases, increasing stored "
               "carbon and the associated CO₂ equivalent.")

    years = np.arange(0, 21)
    plantation_age = max(datetime.now().year - st.session_state["project_info"]["plantation_year"], 1)
    growth_curve = CO2E_T * (1 - np.exp(-years / 8)) / (1 - np.exp(-plantation_age / 8)) if plantation_age > 0 else years
    growth_curve = np.clip(growth_curve, 0, None)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=years, y=growth_curve, mode="lines",
                              line=dict(color="#2E7D32", width=3),
                              fill="tozeroy", fillcolor="rgba(46,125,50,0.12)",
                              name="Projected CO₂e"))
    fig.add_trace(go.Scatter(x=[plantation_age], y=[CO2E_T], mode="markers+text",
                              marker=dict(color="#0B3C5D", size=12),
                              text=["Current"], textposition="top center", name="Current value"))
    fig.update_layout(xaxis_title="Plantation age (years)", yaxis_title="CO₂ equivalent (tCO₂e)",
                       height=380, margin=dict(l=10, r=10, t=30, b=10), plot_bgcolor="white", showlegend=True)
    st.plotly_chart(fig, use_container_width=True)
    note("Illustrative projection based on a standard growth curve, not measured future data.")

# ============================================================
# ANALYSE
# ============================================================
elif page == "Analyse":
    st.markdown("## 📊 5. Analyse")

    section_header("Green Asset Composition", "Species distribution across Blocks A, B & C")
    c1, c2 = st.columns([1.3, 1])
    with c1:
        if species_df is not None:
            agg = species_aggregate(species_df)
            top_n = agg.head(12)
            other_sum = agg["Tree count"].iloc[12:].sum()
            if other_sum > 0:
                top_n = pd.concat([top_n, pd.DataFrame([{"Botanical name": "Other species", "Tree count": other_sum}])])
            fig = px.pie(top_n, names="Botanical name", values="Tree count", hole=0.5,
                         color_discrete_sequence=px.colors.sequential.Greens_r)
            fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=380)
            st.plotly_chart(fig, use_container_width=True)
            note(f"{agg.shape[0]} species recorded across Blocks A, B and C. Top 12 shown individually.")
        else:
            st.markdown("""
            <div class="info-card" style="text-align:center; padding:40px;">
            <b>Data unavailable</b><br>
            <span style="color:#8A93A0;">Species-level data could not be loaded.</span>
            </div>
            """, unsafe_allow_html=True)

    with c2:
        section_header("Green Asset Health Score", "Illustrative composite indicator")
        components = {
            "Survival / Inventory (30%)": "Inventory recorded; reconciliation pending",
            "Growth (25%)": "Height/DBH data available at block level",
            "Canopy (20%)": "Pending field data",
            "Carbon Performance (15%)": "Modelled from inventory",
            "Monitoring Compliance (10%)": "Pending field data",
        }
        rows = "".join([f"<tr><td style='padding:4px 0;'>{k}</td>"
                         f"<td style='text-align:right; color:#8A93A0; font-size:12px;'>{v}</td></tr>"
                         for k, v in components.items()])
        st.markdown(f'<div class="info-card"><table style="width:100%; font-size:13px;">{rows}</table></div>',
                     unsafe_allow_html=True)
        note("Illustrative score — components mature as more field data is captured.")

    st.write("")
    section_header("Key Metrics Summary")
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        kpi_card("Carbon Stock", f"{CARBON_STOCK_T} t C", style="kpi-accent")
    with m2:
        kpi_card("CO₂ Equivalent", f"{CO2E_T} tCO₂e", style="kpi-accent")
    with m3:
        kpi_card("Plantation Area", f"{PLANTATION_AREA_HA} ha")
    with m4:
        kpi_card("Inventory vs Planted", f"{INVENTORY_DIFFERENCE:+,}")

    st.write("")
    p1, p2 = st.columns(2)
    with p1:
        section_header("Planted vs Current Inventory")
        fig2 = go.Figure(go.Bar(x=["Trees Planted", "Current Inventory"],
                                 y=[TREES_PLANTED, CURRENT_INVENTORY],
                                 marker_color=["#0B3C5D", "#4CAF50"],
                                 text=[f"{TREES_PLANTED:,}", f"{CURRENT_INVENTORY:,}"],
                                 textposition="outside"))
        fig2.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="white")
        st.plotly_chart(fig2, use_container_width=True)
    with p2:
        section_header("Biomass Breakdown")
        fig3 = go.Figure(go.Bar(x=["Above-ground", "Below-ground"], y=[AGB_T, BGB_T],
                                 marker_color=["#2E7D32", "#4CAF50"],
                                 text=[f"{AGB_T} t", f"{BGB_T} t"], textposition="outside"))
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
    <li>The model estimates {CARBON_STOCK_T} t C of carbon stock across Blocks A, B and C.</li>
    <li>This corresponds to {CO2E_T} tCO₂e ({CO2E_PER_HA} t/ha) on an equivalent basis.</li>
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
            st.markdown(f'<div class="workflow-box" style="margin-bottom:10px;">{cap}</div>', unsafe_allow_html=True)

    note("Carbon and CO₂e figures are modelled estimates derived from inventory and height data "
         "(see 4. Calculate → Methodology), not independently verified carbon credits.")
