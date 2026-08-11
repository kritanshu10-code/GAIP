# GAIP — Green Asset Intelligence Platform

**Proof-of-concept demonstration dashboard**
Prepared for: **NTPC Anta** — demonstration project: **Abheda Park Afforestation Project**

> ⚠ This is a proof-of-concept / demonstration platform. It is **not** used to claim or issue
> verified carbon credits. All biomass, carbon stock and CO₂e figures shown are labelled
> **Indicative / Modelled / Demonstration values**.

---

## 1. What this is

GAIP demonstrates how scattered plantation data (NTPC records, Forest Department records,
field monitoring) can be converted into a single, traceable **Green Asset** dataset, and how
that dataset can be used to estimate biomass, carbon stock and CO₂ equivalent.

The workflow the app demonstrates:

```
CAPTURE → CONSOLIDATE → MONITOR → CALCULATE → ANALYSE
```

## 2. Requirements

- Python 3.9+
- Windows, macOS or Linux

## 3. Installation

Open a terminal / command prompt in this folder and run:

```
pip install -r requirements.txt
```

If `pip` is not recognised on Windows, use:

```
py -m pip install -r requirements.txt
```

## 4. Running the application

```
py -m streamlit run app.py
```

(On macOS/Linux, `streamlit run app.py` also works if Streamlit is on your PATH.)

The app will open in your browser, normally at `http://localhost:8501`.
The first screen shown is the **GAIP Dashboard**.

## 5. Files in this project

| File              | Purpose                                                             |
|-------------------|----------------------------------------------------------------------|
| `app.py`          | Main Streamlit application (all pages/navigation)                   |
| `requirements.txt`| Python package dependencies                                         |
| `sample_data.csv` | Illustrative demo inventory data for testing the Capture upload page |
| `README.md`       | This file                                                            |

## 6. Navigating the app

Use the sidebar to move between:

- **🏠 Dashboard** — executive summary, KPIs, workflow, Green Asset record
- **🌱 1. Capture** — enter project details, upload/edit CSV or Excel inventory data
- **🗂️ 2. Consolidate** — merges data sources conceptually and flags the +468 tree
  inventory reconciliation
- **📍 3. Monitor** — map of GPS points (uploaded, or clearly labelled demonstration points
  if none are uploaded)
- **🧮 4. Calculate** — Abheda Park biomass/carbon/CO₂e results, with an editable
  "How was this calculated?" methodology panel
- **📊 5. Analyse** — species composition, Green Asset Health Score, executive insights

## 7. About `sample_data.csv`

`sample_data.csv` contains **illustrative demonstration data only**, formatted to match the
recommended inventory fields (`Species`, `Tree_Count`, `Height_m`, `DBH_cm`, `Wood_Density`,
`AGB_t`, `BGB_t`, `Latitude`, `Longitude`, `Plot_ID`). It is provided so you can test the
Capture → Consolidate → Monitor → Analyse flow end-to-end. It is **not** an actual record of
Abheda Park species counts — where real species-level data is unavailable, the app displays
"Data unavailable" rather than inventing figures.

## 8. Core demonstration figures (Abheda Park)

| Metric                    | Value              |
|----------------------------|--------------------|
| Trees planted               | 5,000              |
| Current inventory            | 5,468              |
| Plantation area              | 20.86 ha           |
| Above-ground biomass          | 107.78 t           |
| Below-ground biomass           | 28.02 t            |
| Total biomass                   | 135.80 t           |
| Carbon stock                     | 63.82 t C          |
| CO₂ equivalent                    | 234.02 tCO₂e       |

Calculation assumptions (editable in the app):
- Carbon fraction of dry biomass: 0.47
- BGB / AGB ratio: 0.26
- CO₂ conversion: Carbon × 44/12

## 9. Data integrity principles applied in this app

- The gap between planted (5,000) and current inventory (5,468) is flagged as **"Inventory
  reconciliation required"** — it is never automatically labelled as regeneration or new
  plantation.
- Missing field data (height, DBH, GPS) is shown as **"Field data incomplete"**, never
  silently filled in.
- Species distribution is only charted when real `Species`/`Tree_Count` data is present;
  otherwise the app shows **"Data unavailable"**.
- Map coordinates are only plotted from uploaded data; if none is available, the map is
  clearly labelled **"GIS layer — demonstration only"** using illustrative points, not real
  Abheda Park coordinates.
- The Green Asset Health Score is labelled **"Illustrative score"** and shows
  **"Pending field data"** for components not yet backed by real data.

## 10. Troubleshooting

- **"streamlit: command not found"** → use `py -m streamlit run app.py` instead of
  `streamlit run app.py`.
- **Excel upload fails** → ensure `openpyxl` installed correctly
  (`pip install openpyxl`).
- **Port already in use** → run `py -m streamlit run app.py --server.port 8502`.
