# GAIP — Green Asset Intelligence Platform

**Dashboard prototype prepared for NTPC Anta — Abheda Park Afforestation Project**

---

## 1. What this is

GAIP demonstrates how scattered plantation data (Forest Department inventory, NTPC records,
field monitoring) can be converted into a single, traceable **Green Asset** dataset, and used
to estimate biomass, carbon stock and CO₂ equivalent.

Workflow:

```
CAPTURE → CONSOLIDATE → MONITOR → CALCULATE → ANALYSE
```

## 2. Requirements

- Python 3.9+
- Windows, macOS or Linux

## 3. Installation

```
pip install -r requirements.txt
```

On Windows, if `pip` isn't recognised:

```
py -m pip install -r requirements.txt
```

## 4. Running the application

```
py -m streamlit run app.py
```

Opens at `http://localhost:8501`. First screen is the **GAIP Dashboard**.

## 5. Files in this project

| File               | Purpose                                                        |
|--------------------|-----------------------------------------------------------------|
| `app.py`           | Main Streamlit application                                      |
| `abheda_data.xlsx` | Source workbook — species inventory, block summary, carbon calculation, methodology notes |
| `requirements.txt` | Python dependencies                                              |
| `sample_data.csv`  | Optional demo file for testing the supplementary upload feature on the Capture page |
| `README.md`        | This file                                                        |

**`abheda_data.xlsx` must stay in the same folder as `app.py`** — the app loads all its
core figures and the species/block tables directly from it at startup. If the file is
missing, the app falls back to the same headline totals hard-coded as constants.

## 6. Pages

- **🏠 Dashboard** — KPIs, workflow strip, Green Asset record
- **🌱 1. Capture** — project details form, full source inventory table (Blocks A–C), plus
  optional CSV/Excel upload for supplementary field data (e.g. GPS)
- **🗂️ 2. Consolidate** — block-level summary and the plantation-vs-inventory reconciliation
  (5,000 planted vs 5,468 current inventory)
- **📍 3. Monitor** — map of uploaded GPS points, or an illustrative GIS layer if none uploaded
- **🧮 4. Calculate** — AGB/BGB/carbon/CO₂e results, block-level carbon contribution table, and
  an expandable methodology panel (source notes + editable assumption sliders)
- **📊 5. Analyse** — real species composition chart (48 species across 3 blocks), Green Asset
  Health Score, executive insights, future capabilities

## 7. Data source and figures

Core figures are read live from `abheda_data.xlsx` → `Key_Result` sheet:

| Metric               | Value          |
|-----------------------|----------------|
| Current inventory       | 5,468 trees    |
| Plantation area           | 20.86 ha       |
| Above-ground biomass        | 107.78 t       |
| Below-ground biomass          | 28.02 t        |
| Total biomass                    | 135.80 t       |
| Carbon stock                        | 63.82 t C      |
| CO₂ equivalent                        | 234.02 tCO₂e   |
| CO₂e per hectare                        | 11.22 t/ha     |

Original plantation record (5,000 trees) is not in the workbook and is retained from the
project brief for the reconciliation comparison.

Calculation assumptions (editable in the app, under 4. Calculate → Methodology):
- Carbon fraction of dry biomass: 0.47
- BGB / AGB ratio: 0.26
- CO₂ conversion: Carbon × 44/12

## 8. Methodology notes carried from the source workbook

The workbook's own `Methodology_Notes` sheet documents that DBH was not available in the
Forest Department inventory and was derived as a modelled proxy from average height. These
notes are shown in the app under **4. Calculate → 🔍 How was this calculated? → Methodology**,
alongside the calculation chain and editable assumptions — kept as a single collapsible panel
rather than repeated banners, so the main dashboard views stay clean for presentation while
the calculation basis remains one click away.

## 9. Data integrity principles applied in this app

- The gap between the original plantation record and current inventory is flagged for
  reconciliation, never auto-attributed to a specific cause.
- Species composition is charted from the real Blocks A–C inventory; if that data can't be
  loaded, the app shows "Data unavailable" rather than inventing figures.
- Map coordinates plot from uploaded data only; otherwise the map is clearly captioned as an
  illustrative layer, not real Abheda Park coordinates.
- The Green Asset Health Score is labelled illustrative, with components marked "pending
  field data" where no measurement exists yet.

## 10. Troubleshooting

- **"streamlit: command not found"** → use `py -m streamlit run app.py`.
- **KeyError / workbook not loading** → confirm `abheda_data.xlsx` is in the same folder as
  `app.py` and has not been renamed.
- **Excel upload fails** → ensure `openpyxl` is installed (`pip install openpyxl`).
- **Port already in use** → `py -m streamlit run app.py --server.port 8502`.
