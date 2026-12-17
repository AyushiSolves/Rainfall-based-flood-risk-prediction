# Rainfall-Based Flood Risk Prediction (Central India)

**Course:** SIP30028 — Predictive Analytics & Modelling using Python  
**Author:** Ayushi Agrawal (`BTCB25O1039`) · Group 5 (`GRP-05`)  
**Mentor:** Dr. Anurag Singh Tomar (Centre for Artificial Intelligence, MITS Gwalior)  
**Date:** December 18, 2026  

---

## Overview

This project predicts **next-day river flood risk** across Central Indian river basins (**Godavari, Tapi, Narmada**) using historical flood records from **INDOFLOODS** (`1981–2019`) paired with daily satellite-derived weather from **NASA POWER** (`PRECTOTCORR` rainfall, `T2M` temperature, `RH2M` relative humidity).

Key design choices:
- **Causal forecasting (`day t -> day t+1`):** Uses only weather and rolling rainfall totals (`1d`, `3d`, `7d`, `15d`) available up to day `t`.
- **Chronological 80/20 split:** Trained on `1981–2012` (`33,299` monsoon days) and tested on `2012–2019` (`8,326` days, including `73` new flood onset days) with zero future data leakage.
- **Imbalance-aware evaluation:** Evaluates models with **Macro-F1** and **New Flood Onset Recall** instead of raw accuracy (since predicting *"No flood"* every day scores `96.0%` accuracy with `0%` flood recall).

---

## Key Results (Part B, 3-Class: `No flood` / `Flood` / `Severe`)

| Model | Macro-F1 | Severe Recall | Severe Precision | New Onset Recall |
|---|---:|---:|---:|---:|
| Decision Tree (balanced) | 0.366 | 40.4% | 7.7% | 93.2% |
| **Random Forest (balanced)** | **0.483** | **48.7%** | **18.9%** | **56.2%** |
| Gradient Boosting (unweighted) | 0.483 | 33.9% | 29.1% | 27.4% |
| Gradient Boosting (balanced) | 0.397 | 53.9% | 10.7% | **95.9%** |

- **3-Class merging:** Merging sparse `Low`, `Moderate`, and `High` classes into `Flood` lifts Random Forest Macro-F1 from `0.254` (5-class) to `0.483` (3-class).
- **Rainfall windows:** Multi-day cumulative windows (`7d–15d`) steadily outperform `1-day` rainfall alone (`0.454` -> `0.483` RF Macro-F1).
- **Top drivers:** Relative humidity `RH2M` (`15.1%`), `15-day` rain (`12.2%`), and `7-day` rain (`12.1%`); adding `Basin` lifts RF new-onset recall from `53.4%` to `56.2%`.
- **Part A baseline (`873` flood events, 4 classes):** Random Forest reaches `0.323` Macro-F1 (`0.250` random chance).

---

## Repository Contents

| File | Description |
|---|---|
| `Group5_flood_risk.ipynb` | Executed notebook (Colab + Google Drive ready, includes 6 inline charts) |
| `flood_dataset_central_india.csv` | Central India flood event subset from INDOFLOODS (`873` events) |
| `metadata_indofloods.csv` | Gauge station coordinates, basin names, and catchment attributes |
| `daily_flood_dataset_v2.csv` | Merged `1981–2019` monsoon-day dataset (`41,625` rows across 7 gauges) |
| `results_summary.json` | Saved metrics for Part A, Part B, window ablations, and confusion matrix |
| `Group5_Flood_Risk_Ayushi.pptx` | 6-slide summary presentation (+ `ppt_preview.pdf`) |
| `poster_grp05.pdf` / `.html` | Single-page A3 landscape exhibition poster (+ preview image) |
| `Ayushi_Agrawal_SIP_Report_GRP05.docx` | Full 10-chapter SIP report (+ `report_preview.pdf`) |
| `build_*.py` | Reproducible Python generator scripts for notebook, charts, PPT, poster, and report |

---

## Running the Notebook

1. **Google Colab:** Upload `Group5_flood_risk.ipynb` and place the three CSV files in `My Drive/FloodRisk_GRP05/`, then run **Runtime > Run all**.
2. **Local Python:**
   ```bash
   pip install pandas numpy scikit-learn matplotlib requests nbformat
   jupyter notebook Group5_flood_risk.ipynb
   ```
