import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="GAIP | Green Asset Intelligence Platform", page_icon="🌱", layout="wide")

st.markdown("""
<style>
.main-title{font-size:34px;font-weight:800;color:#123B63}
.sub-title{font-size:17px;color:#555;margin-bottom:20px}
.kpi{padding:16px 10px;border-radius:10px;border:1px solid #D9E1E8;background:#F8FAFC;text-align:center;min-height:110px}
.kpi .label{font-size:13px;color:#52606D}.kpi .value{font-size:26px;font-weight:800;color:#123B63}.kpi .note{font-size:11px;color:#777}
.section{font-size:20px;font-weight:750;color:#123B63;margin-top:12px}
.warning{padding:10px 14px;border-radius:8px;background:#FFF3CD;border:1px solid #F0D98A}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">GAIP | Green Asset Intelligence Platform</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Version 1 — Plantation Carbon Quantification Proof-of-Concept | NTPC Anta</div>', unsafe_allow_html=True)

st.sidebar.header("GAIP V1")
mode = st.sidebar.radio("Data mode", ["Demonstration project", "Enter / upload data"])
st.sidebar.markdown("---")
st.sidebar.write("**Workflow**")
st.sidebar.write("1. Capture → 2. Consolidate → 3. Monitor → 4. Calculate → 5. Analyse")

if mode == "Demonstration project":
    project_name="Abheda Biological Park Plantation"; station="NTPC Anta"; year=2020
    area_ha=20.86; planted=5000; inventory_trees=5468
    agb=107.78; bgb=28.02; biomass=135.80; carbon=63.82; co2e=234.02
    annual=None
    source_note="Existing demonstration-model result; DBH was modelled where field measurements were unavailable."
else:
    c1,c2,c3=st.columns(3)
    project_name=c1.text_input("Green Asset / Project","New Plantation Project")
    station=c2.text_input("NTPC Station","NTPC Anta")
    year=c3.number_input("Plantation Year",1900,2100,2026)
    c4,c5,c6=st.columns(3)
    area_ha=c4.number_input("Plantation Area (ha)",0.0,100000.0,0.0)
    planted=c5.number_input("Original Plantation Target / Planted Trees",0,100000000,0)
    inventory_trees=c6.number_input("Current Inventory Tree Count",0,100000000,0)

    st.markdown('<div class="section">Tree Inventory</div>', unsafe_allow_html=True)
    uploaded=st.file_uploader("Upload CSV or Excel",type=["csv","xlsx"])
    if "inventory" not in st.session_state:
        st.session_state.inventory=pd.DataFrame({
            "Species":["Neem","Khejri","Shisham","Arjun"],
            "Tree_Count":[0,0,0,0],
            "Height_m":[np.nan]*4,"DBH_cm":[np.nan]*4,
            "Wood_Density_t_m3":[np.nan]*4,"AGB_t":[np.nan]*4,"BGB_t":[np.nan]*4})
    if uploaded:
        try:
            st.session_state.inventory=pd.read_csv(uploaded) if uploaded.name.endswith(".csv") else pd.read_excel(uploaded)
            st.success(f"Loaded {len(st.session_state.inventory):,} rows.")
        except Exception as e: st.error(f"Could not read file: {e}")
    st.info("Accepted fields: Species, Tree_Count, Height_m, DBH_cm, Wood_Density_t_m3. Optional: AGB_t and BGB_t. V1 does not invent DBH.")
    df=st.data_editor(st.session_state.inventory,num_rows="dynamic",use_container_width=True,key="editor")
    st.session_state.inventory=df

    st.markdown('<div class="section">Calculation Controls</div>', unsafe_allow_html=True)
    c1,c2,c3=st.columns(3)
    carbon_fraction=c1.number_input("Carbon fraction of dry biomass",0.0,1.0,0.47,0.01)
    bgb_ratio=c2.number_input("BGB / AGB ratio if BGB absent",0.0,2.0,0.26,0.01)
    baseline_c=c3.number_input("Baseline carbon stock (t C), optional",0.0,100000000.0,0.0,0.01)

    for col in ["Tree_Count","Height_m","DBH_cm","Wood_Density_t_m3","AGB_t","BGB_t"]:
        if col not in df.columns: df[col]=np.nan

    def agbr(r):
        if pd.notna(r["AGB_t"]): return float(r["AGB_t"])
        if all(pd.notna(r[x]) for x in ["Tree_Count","DBH_cm","Height_m","Wood_Density_t_m3"]):
            form_factor=0.45
            return r["Tree_Count"]*np.pi*(r["DBH_cm"]/100)**2/4*r["Height_m"]*form_factor*r["Wood_Density_t_m3"]
        return np.nan

    df["Calculated_AGB_t"]=df.apply(agbr,axis=1)
    df["Calculated_BGB_t"]=df.apply(lambda r: float(r["BGB_t"]) if pd.notna(r["BGB_t"]) else (r["Calculated_AGB_t"]*bgb_ratio if pd.notna(r["Calculated_AGB_t"]) else np.nan),axis=1)
    agb=df["Calculated_AGB_t"].sum(min_count=1); bgb=df["Calculated_BGB_t"].sum(min_count=1)
    agb=0 if pd.isna(agb) else agb; bgb=0 if pd.isna(bgb) else bgb
    biomass=agb+bgb; carbon=biomass*carbon_fraction; co2e=carbon*44/12
    annual=(carbon-baseline_c)*44/12 if baseline_c>0 else None
    source_note="Calculated from entered/uploaded inventory using transparent V1 settings."

st.markdown('<div class="section">GAIP Results</div>', unsafe_allow_html=True)
cols=st.columns(6)
for c,(lab,val,note) in zip(cols,[
    ("Green Asset",project_name,station),("Trees",f"{int(planted):,}","NTPC-funded / planted"),
    ("Inventory",f"{int(inventory_trees):,}","Current dataset"),("Area",f"{area_ha:.2f} ha","Plantation area"),
    ("Carbon Stock",f"{carbon:.2f} t C","Indicative/modelled"),("CO₂e",f"{co2e:.2f} tCO₂e","Carbon stock equivalent")]):
    c.markdown(f'<div class="kpi"><div class="label">{lab}</div><div class="value">{val}</div><div class="note">{note}</div></div>',unsafe_allow_html=True)

left,right=st.columns([1.35,1])
with left:
    st.markdown('<div class="section">Calculation Chain</div>',unsafe_allow_html=True)
    st.write(f"**AGB:** {agb:,.2f} t → **BGB:** {bgb:,.2f} t → **Biomass:** {biomass:,.2f} t → **Carbon:** {carbon:,.2f} t C → **CO₂e:** {co2e:,.2f} tCO₂e")
    if annual is None:
        st.markdown('<div class="warning"><b>Annual sequestration:</b> Not quantified. A second time-series measurement/baseline is required.</div>',unsafe_allow_html=True)
    else: st.metric("Change from baseline",f"{annual:,.2f} tCO₂e")
    if mode=="Enter / upload data":
        s=df.groupby("Species",dropna=False)["Tree_Count"].sum().reset_index()
        s=s[s.Tree_Count.fillna(0)>0].sort_values("Tree_Count",ascending=False)
        if not s.empty: st.bar_chart(s.set_index("Species"))

with right:
    st.markdown('<div class="section">Data Quality / Validation</div>',unsafe_allow_html=True)
    for label,ok in [
        ("Tree count",inventory_trees>0),("Plantation area",area_ha>0),
        ("Species",mode=="Demonstration project" or df["Species"].notna().any()),
        ("Height",mode=="Demonstration project" or df["Height_m"].notna().any()),
        ("DBH",mode=="Demonstration project" or df["DBH_cm"].notna().any()),
        ("GPS",False),("Survival",False),("Time-series baseline",annual is not None)]:
        st.write(("🟢" if ok else "🟡")+f" **{label}:** "+("Available" if ok else "Pending / not supplied"))
    st.markdown('<div class="warning"><b>Carbon-credit status:</b> Quantification demonstration only; not a verified carbon-credit claim.</div>',unsafe_allow_html=True)
    st.caption(source_note)

result=pd.DataFrame([{"Project":project_name,"Station":station,"Plantation_Year":year,"Area_ha":area_ha,
"Planted_Trees":planted,"Inventory_Trees":inventory_trees,"AGB_t":agb,"BGB_t":bgb,"Total_Biomass_t":biomass,
"Carbon_Stock_tC":carbon,"CO2e_t":co2e,"Annual_Sequestration_tCO2e":annual if annual is not None else ""}])
st.markdown("---")
st.download_button("Download GAIP Result CSV",result.to_csv(index=False).encode(),"GAIP_result.csv","text/csv")
st.caption("GAIP V1 • Proof-of-concept • Indicative/modelled values are not verified carbon-credit quantities.")
