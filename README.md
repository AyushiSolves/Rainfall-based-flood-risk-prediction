# Rainfall-Based Next-Day Flood Risk Prediction

**Author:** Ayushi Agrawal  
**Date:** December 2026  
**Repository:** [AyushiSolves/Rainfall-based-flood-risk-prediction](https://github.com/AyushiSolves/Rainfall-based-flood-risk-prediction)

Next-day river flood risk forecasting across Central Indian river basins (**Godavari**, **Tapi**, and **Narmada**) using **INDOFLOODS** flood event logs (`1981–2019`) paired with daily satellite-derived weather from the **NASA POWER Agroclimatology API** (`PRECTOTCORR` precipitation, `T2M` temperature, `RH2M` relative humidity).

- **Strictly causal forecasting (`day t -> day t+1`):** Predicts flood risk on day `t+1` using only weather, multi-day cumulative rainfall windows (`1d`, `3d`, `7d`, `15d`), coordinates, calendar month, and one-hot `Basin` indicators available up to day `t`.
- **Leak-free chronological 80/20 split:** Trained on `33,299` monsoon-day rows (`1981-06-01` to `2012-06-14`) and evaluated on `8,326` unseen days (`2012-06-15` to `2019-10-31`) containing `73` new flood onset transitions.
- **Imbalance-aware evaluation:** Evaluates models using **Macro-F1**, **Severe Precision/Recall**, and **New Flood Onset Recall** rather than raw accuracy (predicting *"No flood"* every day reaches `96.0%` accuracy with `0%` flood recall).

---

## Research Deliverables

| Category | Files | Description |
|---|---|---|
| **Research Paper** | [Ayushi_Agrawal_Flood_Risk_Research_Paper.pdf](Ayushi_Agrawal_Flood_Risk_Research_Paper.pdf), [Ayushi_Agrawal_Flood_Risk_Research_Paper.docx](Ayushi_Agrawal_Flood_Risk_Research_Paper.docx) | 10-page paper covering data curation, equations, ablation studies, and discussion |
| **Research Poster** | [research_poster.pdf](research_poster.pdf), [research_poster_preview.png](research_poster_preview.png) | Single-page A3 landscape visual summary of pipeline, results, and drivers |
| **Executed Notebook** | [Rainfall_Based_Flood_Risk_Prediction.ipynb](Rainfall_Based_Flood_Risk_Prediction.ipynb) | End-to-end executed Colab/Jupyter notebook with inline tables and charts |
| **Datasets & Metrics** | [flood_dataset_central_india.csv](flood_dataset_central_india.csv), [metadata_indofloods.csv](metadata_indofloods.csv), [daily_flood_dataset_v2.csv](daily_flood_dataset_v2.csv), [results_summary.json](results_summary.json) | `873` Part A events, gauge metadata, `41,625` Part B daily rows across `7` gauges, and saved metrics |
| **Build Scripts & Figures** | [build_notebook.py](build_notebook.py), [build_research_paper.py](build_research_paper.py), [build_poster.py](build_poster.py), [build_arch_diagram.py](build_arch_diagram.py), `chart_*.png` | Reproducible Python generators and exported figures (`chart_architecture.png`, `chart_basin_overview.png`, `chart_part_a_windows.png`, `chart_models.png`, `chart_confusion_3class.png`, `chart_windows.png`, `chart_importance.png`) |

![Research Poster Preview](research_poster_preview.png)

---

## Key Methodology & Findings

### 1. Part A: Event-Level Severity Classification (`873` Flood Events)
Across `873` Central India flood events (`405` Severe, `206` Low, `152` Moderate, `110` High) split chronologically `80/20` (`698` train / `175` test) using pre-flood rainfall (`T1d`–`T10d`) and catchment traits:
- **Random Forest (balanced):** `0.323` Macro-F1 (vs `0.250` random-chance baseline across 4 classes)
- **Gradient Boosting (balanced / unweighted):** `0.310` / `0.298` Macro-F1
- **Decision Tree (balanced):** `0.277` Macro-F1

### 2. Part B: Next-Day Forecast (`41,625` Monsoon Days, 3-Class: `No flood` / `Flood` / `Severe`)

| Model | Macro-F1 | Severe Recall | Severe Precision | New Onset Recall |
|---|---:|---:|---:|---:|
| Decision Tree (balanced) | 0.366 | 40.4% | 7.7% | 93.2% |
| **Random Forest (balanced)** | **0.483** | **48.7%** | **18.9%** | **56.2%** |
| Gradient Boosting (unweighted) | 0.483 | 33.9% | 29.1% | 27.4% |
| Gradient Boosting (balanced) | 0.397 | 53.9% | 10.7% | **95.9%** |

- **3-Class merging:** Merging sparse intermediate tiers (`Low`: `49`, `Moderate`: `33`, `High`: `20` test days) into a single `Flood` tier (`102` test days) lifts Random Forest Macro-F1 from `0.254` (5-class) to `0.483` (3-class).
- **Multi-day cumulative rainfall windows:** On Part B (Random Forest), Macro-F1 rises steadily from `0.454` (`1-day`) -> `0.455` (`3-day`) -> `0.464` (`7-day`) -> `0.468` (`15-day`) -> `0.483` (`All windows`), while Severe recall improves from `35.7%` to `48.7%`.
- **Top feature drivers (Random Forest):** Relative humidity `RH2M` (`15.1%`), `15-day` cumulative rain (`12.2%`), `7-day` cumulative rain (`12.1%`), and `3-day` cumulative rain (`10.7%`).
- **Basin context impact:** Including one-hot `Basin` indicators raises Random Forest 3-class Macro-F1 from `0.477` to `0.483` and new-onset recall from `53.4%` to `56.2%`.
- **Onset sensitivity vs. false-alarm trade-off:** Inverse-frequency sample weighting enables Gradient Boosting to detect `95.9%` (`70/73`) of new flood onsets (vs `27.4%` unweighted) at lower Severe precision (`10.7%`).
- **Key data limitation:** INDOFLOODS provides event peak levels rather than continuous daily river gauge heights (`river_gauge_lag1`), which caps next-day Severe precision (`18.9%` for Random Forest).

---

## How to Run

### Google Colab
1. Upload [Rainfall_Based_Flood_Risk_Prediction.ipynb](Rainfall_Based_Flood_Risk_Prediction.ipynb) to Google Colab.
2. Place `flood_dataset_central_india.csv` and `metadata_indofloods.csv` (and optionally `daily_flood_dataset_v2.csv`) inside `My Drive/FloodRisk_Prediction/` (matching `DRIVE_DIR` in `build_notebook.py`).
3. Run **Runtime > Run all**.

### Local Python
1. Install dependencies and launch the notebook:
   ```bash
   pip install pandas numpy scikit-learn matplotlib requests nbformat jupyter
   jupyter notebook Rainfall_Based_Flood_Risk_Prediction.ipynb
   ```
2. Regenerate project artifacts from scripts (requires `python-docx` and `Pillow` for the paper/poster builds):
   ```bash
   python build_notebook.py
   python build_arch_diagram.py
   python build_research_paper.py
   python build_poster.py
   ```

---

## Data Sources
- **INDOFLOODS:** S. K. Kuntla and M. Saharia (2025), *Bulletin of the American Meteorological Society*, DOI: `10.1175/BAMS-D-24-0008.1` (Zenodo `14584655`, CC BY 4.0).
- **NASA POWER:** Langley Research Center Agroclimatology Daily API (`PRECTOTCORR`, `T2M`, `RH2M`, 1981–2019 Jun–Oct monsoon window).
