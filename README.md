# A/B Experimentation Framework for Product Analytics

A reproducible framework for analyzing simulated product A/B experiments — from synthetic data generation through statistical validation, primary metric testing, variance reduction, and segment-level diagnostics.

## Overview

This project models a realistic online experiment with common production complications:

- **200K users** observed over **30 days** (~6M event rows)
- 50/50 control vs treatment assignment at the user level
- Heterogeneous treatment effects (stronger lift for new vs returning users)
- Traffic ramp-up, weekend seasonality, and novelty decay
- Simulated tracking loss (~2% of rows)
- Guardrail metrics (refunds, session time, latency)

The analysis notebook walks through the full experimentation workflow a product analytics team would run before shipping a change.

## Project Structure

```
├── data_generator.py              # Synthetic experiment data (reproducible, seed=42)
├── ab_experiment_analysis.ipynb   # Full A/B analysis pipeline
├── requirements.txt
└── .gitignore                     # Excludes generated CSV (~380 MB)
```

> **Note:** `ab_experiment_dataset.csv` is not committed (exceeds GitHub's 100 MB limit). Generate it locally before running the notebook.

## Getting Started

```bash
git clone https://github.com/Jayaprakash-030/ab-experimentation-framework-for-product-analytics.git
cd ab-experimentation-framework-for-product-analytics

pip install -r requirements.txt

# Generate dataset (~2–5 min, ~380 MB on disk)
python data_generator.py

jupyter notebook ab_experiment_analysis.ipynb
```

## Synthetic Experiment Design

`data_generator.py` simulates user-level randomization with daily event-level observations.

| Parameter | Value |
|-----------|-------|
| Users | 200,000 |
| Days | 30 |
| Base conversion rate | 10% |
| Lift (new users) | +2 pp |
| Lift (returning users) | +0.5 pp |
| User mix | 40% new / 60% returning |
| Device mix | 70% mobile / 30% desktop |
| Regions | AM (50%), EU (30%), APAC (20%) |

**Realistic complications baked in:**

| Effect | Description |
|--------|-------------|
| Traffic ramp-up | Treatment exposure increases over early days |
| Seasonality | Weekend conversion boost (1.2×) |
| Novelty effect | Elevated early lift that decays over time |
| Tracking loss | ~2% of conversion/revenue values set to null |
| Refunds | 5% refund rate on conversions (guardrail) |

### Output schema

| Column | Description |
|--------|-------------|
| `user_id` | Unique user identifier |
| `user_type` | `new` or `returning` |
| `device` | `mobile` or `desktop` |
| `region` | `AM`, `EU`, or `APAC` |
| `pre_sessions` | Pre-experiment session count |
| `pre_revenue` | Pre-experiment revenue (used for CUPED) |
| `variant` | `control` or `treatment` |
| `day` | Experiment day (0–29) |
| `conversion` | Binary conversion flag |
| `revenue` | Revenue per user-day |
| `refund` | Refund indicator |
| `session_time` | Engagement metric |
| `latency_ms` | System performance guardrail |

## Analysis Pipeline

`ab_experiment_analysis.ipynb` follows a standard product analytics experimentation checklist:

### 1. Data loading & quality
- Load generated dataset
- Handle missing values from tracking loss
- Inspect variant balance and baseline metrics

### 2. SRM detection (Sample Ratio Mismatch)
- Chi-square test on user-level variant allocation
- Validates that randomization was not broken by logging or assignment bugs

### 3. Conversion analysis
- Aggregate to user-level conversion flags
- Compute conversion rate lift (control vs treatment)
- Two-proportion z-test for statistical significance
- 95% confidence interval on the difference

### 4. Revenue analysis
- Bootstrap resampling (5,000 iterations) for revenue-per-user lift
- 95% confidence interval from bootstrap distribution
- Significance decision based on whether CI excludes zero

### 5. CUPED variance reduction
- Use pre-experiment `pre_revenue` as a covariate
- Adjust post-experiment revenue to reduce variance
- Compare raw vs CUPED-adjusted treatment effect estimates

### 6. Segment analysis
- Break down conversion and revenue by `user_type` (new vs returning)
- Surfaces heterogeneous treatment effects across user segments

## Tech Stack

- **Python 3.12**
- **pandas**, **NumPy** — data manipulation
- **scipy**, **statsmodels** — statistical tests (chi-square, z-test, confidence intervals)
- **matplotlib**, **seaborn** — visualization
- **Jupyter** — interactive analysis

## Key Takeaways

- Always check **SRM** before interpreting results — a broken split invalidates everything downstream
- **Conversion** and **revenue** require different statistical approaches (proportions vs bootstrap for skewed continuous outcomes)
- **CUPED** can tighten revenue estimates when strong pre-experiment covariates exist
- **Segment cuts** reveal whether a global win is driven by one population or is broadly distributed

## License

Portfolio / educational project. Synthetic data only — no real user data.
