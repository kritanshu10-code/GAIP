import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title='GAIP | Green Asset Intelligence Platform', page_icon='🌱', layout='wide')

st.markdown('''<style>
.stApp{background:#F7F9FB}.title{font-size:34px;font-weight:800;color:#123B63}.sub{font-size:16px;color:#667085;margin-bottom:22px}
.kpi{background:white;border:1px solid #D9E2EA;border-radius:12px;padding:16px 10px;min-height:115px;text-align:center}
.lab{font-size:13px;color:#667085}.val{font-size:26px;font-weight:800;color:#123B63}.note{font-size:11px;color:#98A2B3}
.flow{background:#EFF7F1;border:1px solid #B7D9BE;border-radius:12px;padding:15px;text-align:center;font-weight:700;color:#216A36}
.card{background:white;border:1px solid #D9E2EA;border-radius:12px;padding:16px;margin-bottom:12px}
.warn{background:#FFF6E5;border:1px solid #F0D39A;border-radius:10px;padding:12px}.good{background:#ECF8EF;border:1px solid #B9DFC0;border-radius:10px;padding:12px}
</style>''', unsafe_allow_html=True)

DEMO={'project':'Abheda Biological Park Plantation','station':'NTPC Anta','year':2020,'area':20.86,'planted':5000,'inventory':5468,'agb':107.78,'bgb':28.02,'biomass':135.80,'carbon':63.82,'co2e':234.02}

if 'project' not in st.session_state:
    st.session_state.project=DEMO['project']; st.session_state.station=DEMO['station']; st.session_state.year=DEMO['year']
    st.session_state.area=DEMO['area']; st.session_state.planted=DEMO['planted']; st.session_state.inventory=DEMO['inventory']
if 'tree_df' not in st.session_state:
    st.session_state.tree_df=pd.DataFrame({'Species':['Neem','Khejri','Shisham','Arjun'],'Tree_Count':[2000,1000,0,0],
        'Height_m':[6.0,np.nan,np.nan,np.nan],'DBH_cm':[2.0,np.nan,np.nan,np.nan],
        'Wood_Density_t_m3':[np.nan]*4,'AGB_t':[4.0,np.nan,np.nan,np.nan],'BGB_t':[np.nan]*4})

def kpi(c,label,value,note=''):
    c.markdown(f'<div class="kpi"><div class="lab">{label}</div><div class="val">{value}</div><div class="note">{note}</div></div>',unsafe_allow_html=True)

def validation():
    d=int(st.session_state.inventory)-int(st.session_state.planted)
    if d>0:return f'Inventory exceeds plantation record by {d:,} trees. Verify natural regeneration, additional plantation or duplicate records.'
    if d<0:return f'Current inventory is {abs(d):,} trees below the original plantation record. Verify survival and field inventory.'
    return 'Plantation count and current inventory count are aligned.'

st.sidebar.markdown('## 🌱 GAIP V1.1'); st.sidebar.caption('Green Asset Intelligence Platform'); st.sidebar.markdown('---')
page=st.sidebar.radio('Platform Modules',['🏠 Dashboard','1. Capture','2. Consolidate','3. Monitor','4. Calculate','5. Analyse'])
st.sidebar.markdown('---'); st.sidebar.markdown('### Current Green Asset')
st.sidebar.write(f"**Project:** {st.session_state.project}"); st.sidebar.write(f"**Station:** {st.session_state.station}"); st.sidebar.write(f"**Year:** {st.session_state.year}")
st.sidebar.markdown('---'); st.sidebar.caption('GAIP V1.1 • Proof-of-concept')

if page=='🏠 Dashboard':
    st.markdown('<div class="title">GAIP | Green Asset Intelligence Platform</div>',unsafe_allow_html=True)
    st.markdown('<div class="sub">Carbon & Green Asset Performance Dashboard — NTPC Anta</div>',unsafe_allow_html=True)
    cs=st.columns(6)
    for c,l,v,n in [(cs[0],'Trees Planted',f"{st.session_state.planted:,}",'Original plantation'),(cs[1],'Current Inventory',f"{st.session_state.inventory:,}",'Current dataset'),(cs[2],'Plantation Area',f"{st.session_state.area:.2f} ha",'Recorded area'),(cs[3],'Carbon Stock',f"{DEMO['carbon']:.2f} t C",'Indicative / modelled'),(cs[4],'CO₂e Stock',f"{DEMO['co2e']:.2f} tCO₂e",'Equivalent carbon stock'),(cs[5],'Data Status','Review','Validation required')]: kpi(c,l,v,n)
    st.markdown('### Green Asset Intelligence Workflow')
    fs=st.columns(5)
    for c,(n,t,d) in zip(fs,[('1','CAPTURE','Collect plantation & field data'),('2','CONSOLIDATE','Create one standard dataset'),('3','MONITOR','Verify location & existence'),('4','CALCULATE','Biomass → Carbon → CO₂e'),('5','ANALYSE','Performance & projections')]): c.markdown(f'<div class="flow"><b>{n}. {t}</b><br>{d}</div>',unsafe_allow_html=True)
    st.markdown('### Carbon Performance — Illustrative Growth')
    st.line_chart(pd.DataFrame({'Estimated CO₂e (tCO₂e)':[234.02,820,1740,2820,3970]},index=[2026,2031,2036,2041,2046]),height=300)
    a,b=st.columns([1.2,1])
    with a:
        msg=validation(); st.markdown(f'<div class="warn">⚠️ <b>Data validation:</b> {msg}</div>',unsafe_allow_html=True) if int(st.session_state.inventory)!=int(st.session_state.planted) else st.markdown(f'<div class="good">🟢 <b>Data validation:</b> {msg}</div>',unsafe_allow_html=True)
        st.markdown('<div class="card"><b>What GAIP adds</b><p>Moves plantation reporting from <b>trees planted</b> toward a measurable <b>green asset</b> with location, inventory, growth, biomass and carbon information.</p></div>',unsafe_allow_html=True)
    with b:
        st.markdown('### Current Calculation'); st.write(f"AGB: **{DEMO['agb']:.2f} t**"); st.write(f"BGB: **{DEMO['bgb']:.2f} t**"); st.write(f"Total biomass: **{DEMO['biomass']:.2f} t**"); st.write(f"Carbon stock: **{DEMO['carbon']:.2f} t C**"); st.write(f"CO₂e: **{DEMO['co2e']:.2f} tCO₂e**")

elif page=='1. Capture':
    st.markdown('<div class="title">1. CAPTURE</div>',unsafe_allow_html=True); st.markdown('<div class="sub">Capture the raw information that defines the green asset.</div>',unsafe_allow_html=True)
    st.markdown('### Plantation Establishment Data'); a,b,c=st.columns(3)
    st.session_state.project=a.text_input('Green Asset / Project Name',st.session_state.project); st.session_state.station=b.text_input('NTPC Station',st.session_state.station); st.session_state.year=c.number_input('Plantation Year',1900,2100,int(st.session_state.year))
    a,b,c=st.columns(3); st.session_state.area=a.number_input('Plantation Area (ha)',0.0,100000.0,float(st.session_state.area),0.01); st.session_state.planted=b.number_input('Trees Planted',0,100000000,int(st.session_state.planted)); st.session_state.inventory=c.number_input('Current Inventory Trees',0,100000000,int(st.session_state.inventory))
    st.markdown('### Tree Inventory'); up=st.file_uploader('Upload NTPC / Forest Department CSV or Excel',type=['csv','xlsx'])
    if up:
        try: st.session_state.tree_df=pd.read_csv(up) if up.name.lower().endswith('.csv') else pd.read_excel(up); st.success(f'Loaded {len(st.session_state.tree_df):,} rows.')
        except Exception as e: st.error(f'Could not read the file: {e}')
    st.info('Recommended fields: Species, Tree_Count, Height_m, DBH_cm, Wood_Density_t_m3. Optional: AGB_t and BGB_t. GAIP does not invent missing field measurements.')
    st.session_state.tree_df=st.data_editor(st.session_state.tree_df,num_rows='dynamic',use_container_width=True)
    st.markdown('### Data Sources'); a,b,c,d=st.columns(4); a.checkbox('NTPC plantation record',True); b.checkbox('Forest Department record',True); c.checkbox('Field measurement'); d.checkbox('GPS survey')

elif page=='2. Consolidate':
    st.markdown('<div class="title">2. CONSOLIDATE</div>',unsafe_allow_html=True); st.markdown('<div class="sub">Convert scattered plantation information into one standard Green Asset dataset.</div>',unsafe_allow_html=True)
    a,b,c=st.columns(3)
    for col,title,txt in [(a,'NTPC Records','Plantation target • PR / expenditure • project details'),(b,'Forest Department','Species • plantation area • tree inventory'),(c,'Field Monitoring','Height / DBH • survival • GPS coordinates')]: col.markdown(f'<div class="card"><b>{title}</b><p>{txt}</p></div>',unsafe_allow_html=True)
    st.markdown('### Reconciliation Check'); a,b,c=st.columns(3); diff=int(st.session_state.inventory)-int(st.session_state.planted); kpi(a,'Original Plantation',f"{st.session_state.planted:,}",'Recorded'); kpi(b,'Current Inventory',f"{st.session_state.inventory:,}",'Current dataset'); kpi(c,'Difference',f"{diff:+,}",'Requires reconciliation')
    st.markdown(f'<div class="warn">⚠️ <b>Reconciliation:</b> {validation()}</div>' if diff else '<div class="good">🟢 <b>Reconciliation:</b> Counts currently align.</div>',unsafe_allow_html=True)
    st.markdown('### Standardised Green Asset Dataset'); st.dataframe(st.session_state.tree_df,use_container_width=True,hide_index=True)

elif page=='3. Monitor':
    st.markdown('<div class="title">3. MONITOR</div>',unsafe_allow_html=True); st.markdown('<div class="sub">Establish where the green asset exists and create a traceable monitoring record.</div>',unsafe_allow_html=True)
    st.info('Interactive GIS/GPS is the next technical layer. V1.1 provides the monitoring structure for the presentation prototype.')
    a,b,c=st.columns(3); kpi(a,'Plantation Boundary','Pending','GIS layer'); kpi(b,'GPS Points','Pending','Field verification'); kpi(c,'Survival Monitoring','Pending','Periodic update')
    st.markdown('### Example Monitoring Record'); st.dataframe(pd.DataFrame({'Plot ID':['A-01','A-02','B-01','B-02'],'GPS Status':['Pending']*4,'Species':['Neem','Khejri','Shisham','Arjun'],'Field Status':['To verify']*4}),use_container_width=True,hide_index=True)
    st.markdown('<div class="card"><b>Why monitoring matters</b><p>GAIP links the carbon calculation to the <b>physical existence and location</b> of the plantation asset. Future versions can connect GPS, GIS, field photographs and remote sensing.</p></div>',unsafe_allow_html=True)

elif page=='4. Calculate':
    st.markdown('<div class="title">4. CALCULATE</div>',unsafe_allow_html=True); st.markdown('<div class="sub">Convert plantation measurements into biomass, carbon stock and CO₂ equivalent.</div>',unsafe_allow_html=True)
    a,b,c=st.columns(3); a.number_input('Carbon fraction of dry biomass',0.0,1.0,0.47,0.01); b.number_input('BGB / AGB ratio',0.0,2.0,0.26,0.01); c.number_input('Baseline carbon stock (t C)',0.0,100000000.0,0.0,0.01)
    st.markdown('### Calculation Chain'); cs=st.columns(5)
    for col,l,v in zip(cs,['Above-ground Biomass','Below-ground Biomass','Total Biomass','Carbon Stock','CO₂ Equivalent'],[f"{DEMO['agb']:.2f} t",f"{DEMO['bgb']:.2f} t",f"{DEMO['biomass']:.2f} t",f"{DEMO['carbon']:.2f} t C",f"{DEMO['co2e']:.2f} tCO₂e"]): kpi(col,l,v,'Demonstration')
    st.markdown('### Methodology Transparency'); st.markdown('<div class="card"><b>Input</b>: Species + tree count + field measurements<br>↓<br><b>Biomass estimation</b>: Species / selected allometric methodology<br>↓<br><b>Carbon stock</b>: Biomass × selected carbon fraction<br>↓<br><b>CO₂e</b>: Carbon stock converted to CO₂ equivalent<br><br><b>Important:</b> Demonstration result is indicative/modelled. Final methodology, field measurements and validation must be approved before formal claims.</div>',unsafe_allow_html=True)
    st.markdown('<div class="warn">⚠️ <b>Annual sequestration:</b> A single carbon-stock measurement should not automatically be labelled annual sequestration. Repeat measurements and a baseline are needed to establish annual change.</div>',unsafe_allow_html=True)

else:
    st.markdown('<div class="title">5. ANALYSE</div>',unsafe_allow_html=True); st.markdown('<div class="sub">Turn consolidated data into management information and future projections.</div>',unsafe_allow_html=True)
    st.markdown('### Carbon Stock Projection — Illustrative'); st.line_chart(pd.DataFrame({'Estimated CO₂e (tCO₂e)':[234.02,820,1740,2820,3970]},index=[2026,2031,2036,2041,2046]),height=320)
    st.markdown('### Species Inventory'); df=st.session_state.tree_df
    if 'Species' in df and 'Tree_Count' in df:
        s=df.groupby('Species',dropna=False)['Tree_Count'].sum().reset_index(); s=s[s.Tree_Count.fillna(0)>0].sort_values('Tree_Count',ascending=False); st.bar_chart(s.set_index('Species')); st.dataframe(s,use_container_width=True,hide_index=True)
    st.markdown('### Management Insights');
    for x in ['Identify plantations with incomplete monitoring data.','Compare planted trees with current inventory and flag reconciliation gaps.','Track growth and carbon stock as the plantation matures.','Create a standard dataset supporting future ESG and carbon-accounting requirements.']: st.write('• '+x)
    st.markdown('<div class="card"><b>Future-ready direction</b><p><b>Carbon Accounting → ESG Reporting → GIS Monitoring → Performance Benchmarking → Carbon Market Readiness</b></p></div>',unsafe_allow_html=True)

st.markdown('---'); st.caption('GAIP V1.1 • Green Asset Intelligence Platform • NTPC Anta • Proof-of-concept')
