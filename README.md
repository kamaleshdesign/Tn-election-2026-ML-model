# TN 2026 Election ML Prediction Engine

Self-tuning ML pipeline predicting 2026 Tamil Nadu Assembly election outcomes across all 234 constituencies — combining historical data, live ECI scraping, opinion polls, and manifesto scoring.

---

## Tech Stack

| Layer | Technology |
|---|---|
| ML Ensemble | scikit-learn — HistGradientBoosting × 2 + RandomForest (soft-vote) |
| Historical Model | GradientBoosting (2001–2021, 1,080 rows, ~91% CV accuracy) |
| Live Scraping | Scrapling + BeautifulSoup (stealth, anti-bot) |
| Survey Blending | 6 polls weighted ensemble |
| Data | pandas, NumPy |
| Model Cache | pickle — skips retraining on result day |

---

## Model Map

![TN 2026 Election ML — Model Map](docs/assets/model_map.png)

## Model Architecture

![TN 2026 Election ML Pipeline](docs/assets/model_architecture.png)

---

## Project Structure

```
TN 2026 election ml model/
│
├── README.md                              ← project entry point
├── requirements.txt                       ← dependencies
├── pyproject.toml
│
├── src/                                   ← all Python source scripts
│   ├── live_self_tuning_model.py          ← MAIN: live ECI sync + self-retraining
│   ├── retrain_with_tvk.py               ← 3-layer hybrid (GBM + Survey + Manifesto)
│   ├── generate_predictions.py            ← base Random Forest (234 seats)
│   ├── train_verify.py                    ← CV accuracy & classification report
│   ├── fine_tuned_predictions.py          ← turnout-scaled HistGBM run
│   ├── predict_history_based.py           ← pure historical model
│   ├── chennai_ground_predictions.py      ← Chennai-specific model
│   ├── scrape_tn.py                       ← ECI & news scraper utilities
│   ├── format_candidates.py               ← candidate data formatter
│   ├── finetune.py                        ← hyperparameter search
│   └── inject_hybrid_model.py             ← notebook injection helper
│
├── data/                                  ← raw inputs only
│   ├── tn_elections_2026_data.csv         ← 2026 candidate master (234 seats)
│   ├── tn_elections_formatted_candidates.csv
│   └── constituency_history_raw.js        ← historical results 2001–2021
│
├── results/                               ← all prediction outputs & logs
│   ├── live_self_tuned_predictions.csv    ← live result-day projections
│   ├── tn_2026_finetuned_final.csv        ← fine-tuned wave model output
│   ├── tn_2026_final_v3_predictions.csv   ← hybrid v3 model output
│   ├── tn_elections_2026_predictions.csv  ← base RF model output
│   └── live_ingested_results.csv          ← last ECI live data cache
│
├── models/                                ← serialized trained models
│   └── model_cache.pkl                    ← cached ensemble (skips retrain)
│
├── docs/                                  ← documentation & HTML outputs
│   ├── assets/
│   │   ├── model_map.png                  ← mind map diagram
│   │   └── model_architecture.png         ← pipeline architecture diagram
│   └── tn_2026_manifesto_comparison.html  ← interactive manifesto report
│
├── scripts/                               ← notebooks & utility scripts
│   ├── Modeltraining.ipynb
│   └── organize_project.sh
│
└── ui/                                    ← frontend React components
    └── remixed-71782a1c.tsx               ← manifesto comparison UI
```

---

## Usage

```bash
pip install -r requirements.txt
python -m camoufox fetch          # one-time browser setup
```

```bash
cd src

# Base predictions
python generate_predictions.py

# Full hybrid model
python retrain_with_tvk.py

# Live self-tuning (run repeatedly on result day)
python live_self_tuning_model.py

# Verify accuracy
python train_verify.py
```

---

## How It Works

4-layer blend per constituency:

1. **History (20%)** — GBM trained on 2001–2021 incumbency cycles
2. **Surveys (50%)** — Weighted ensemble of 6 polls
3. **Manifesto (20%)** — TVK/DMK/ADMK scores across 11 policy sectors
4. **Live ECI (dynamic)** — Auto-calibrates per-alliance wave multipliers as counts roll in

---

## Model Results

### Model 1 — Base Random Forest
> Features: age, criminal, incumbent, electors, party/alliance encoding · CV Accuracy: **98%**

| Alliance | Seats | Share |
|---|---|---|
| **SPA (DMK Alliance)** | **232** | **99.1%** |
| NDA (AIADMK + BJP) | 2 | 0.9% |
| TVK | 0 | 0.0% |

---

### Model 2 — Hybrid v3 (GBM + Survey + Manifesto)
> 3-layer blend: 30% Historical GBM + 50% Survey + 20% Manifesto · GBM CV: **91%**

| Alliance | Seats | Share |
|---|---|---|
| **SPA (DMK Alliance)** | **178** | **76.1%** |
| NDA (AIADMK + BJP) | 56 | 23.9% |
| TVK | 0 | 0.0% |

---

### Model 3 — Fine-Tuned HistGBM (TVK Wave Scenario)
> HistGradientBoosting + turnout-scaled wave · Ensemble CV: **85.98%**

| Alliance | Seats | Share |
|---|---|---|
| **TVK** | **180** | **76.9%** |
| SPA (DMK Alliance) | 54 | 23.1% |
| NDA (AIADMK + BJP) | 0 | 0.0% |

---

### Model 4 — Live Self-Tuned Ensemble (Result Day)
> HGB×2 + RF soft-vote · Wave multipliers auto-calibrated from live ECI data

| Alliance | Seats | Share |
|---|---|---|
| **SPA (DMK Alliance)** | **153** | **65.4%** |
| NDA (AIADMK + BJP) | 81 | 34.6% |
| TVK | 0 | 0.0% |

> *Note: Live model synced against Bihar 2025 ECI data (TN 2026 portal not live yet). Multipliers will auto-recalibrate on actual result day.*

---

### Summary Across All Models

| Model | TVK | SPA | NDA | CV Accuracy |
|---|---|---|---|---|
| Base Random Forest | 0 | 232 | 2 | ~98% |
| Hybrid v3 (GBM+Survey+Manifesto) | 0 | 178 | 56 | ~91% |
| Fine-Tuned HistGBM (TVK Wave) | **180** | 54 | 0 | ~86% |
| Live Self-Tuned Ensemble | 0 | 153 | 81 | ~86% |

> Majority mark: **118 seats**

---

## License
MIT
