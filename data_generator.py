import numpy as np
import pandas as pd

np.random.seed(42)

# -----------------------------
# Experiment parameters
# -----------------------------
N_USERS = 200000
DAYS = 30

BASE_CONVERSION = 0.10
LIFT_NEW = 0.02
LIFT_RETURNING = 0.005

# -----------------------------
# User base generation
# -----------------------------
users = pd.DataFrame({
    "user_id": np.arange(N_USERS),
    "user_type": np.random.choice(["new", "returning"], N_USERS, p=[0.4, 0.6]),
    "device": np.random.choice(["mobile", "desktop"], N_USERS, p=[0.7, 0.3]),
    "region": np.random.choice(["AM", "EU", "APAC"], N_USERS, p=[0.5, 0.3, 0.2])
})

# historical behavior
users["pre_sessions"] = np.random.poisson(3, N_USERS)
users["pre_revenue"] = np.random.gamma(2, 20, N_USERS).round(2)

# -----------------------------
# Expand users across days
# -----------------------------
data = users.loc[users.index.repeat(DAYS)].reset_index(drop=True)
data["day"] = np.tile(np.arange(DAYS), N_USERS)

# -----------------------------
# Traffic ramp-up schedule
# -----------------------------
def treatment_prob(day):
    if day < 3:
        return 0.05
    elif day < 6:
        return 0.10
    elif day < 10:
        return 0.25
    else:
        return 0.50

users["variant"] = np.random.choice( ["control","treatment"], size=N_USERS, p=[0.5,0.5] ) 
data = users.loc[users.index.repeat(DAYS)].reset_index(drop=True) 
data["day"] = np.tile(np.arange(DAYS), N_USERS)

# -----------------------------
# Seasonality (weekend boost)
# -----------------------------
dow = data["day"] % 7
seasonality = np.where(dow >= 5, 1.2, 1.0)

# -----------------------------
# Novelty effect
# -----------------------------
novelty_factor = np.where(
    data["day"] < 5, 1.5,
    np.where(data["day"] < 15, 1.0, 0.7)
)

# -----------------------------
# Conversion probability
# -----------------------------
conversion_prob = BASE_CONVERSION * seasonality

lift = np.where(
    data["user_type"] == "new",
    LIFT_NEW,
    LIFT_RETURNING
)

lift = lift * novelty_factor

conversion_prob = np.where(
    data["variant"] == "treatment",
    conversion_prob + lift,
    conversion_prob
)

conversion_prob = np.clip(conversion_prob, 0, 1)

# -----------------------------
# Simulate conversions
# -----------------------------
data["conversion"] = np.random.binomial(1, conversion_prob)

# -----------------------------
# Revenue generation
# -----------------------------
data["revenue"] = 0.0

purchase_mask = data["conversion"] == 1

data.loc[purchase_mask, "revenue"] = np.random.lognormal(
    mean=3.5,
    sigma=0.7,
    size=purchase_mask.sum()
)

data["revenue"] = data["revenue"].round(2)

# -----------------------------
# Refund guardrail
# -----------------------------
refund_prob = 0.05

data["refund"] = np.where(
    (data["conversion"] == 1) &
    (np.random.rand(len(data)) < refund_prob),
    1,
    0
)

# -----------------------------
# Engagement metrics
# -----------------------------
data["session_time"] = np.random.gamma(
    shape=2,
    scale=6,
    size=len(data)
).round(2)

# -----------------------------
# System latency metric
# -----------------------------
data["latency_ms"] = np.random.normal(
    loc=120,
    scale=20,
    size=len(data)
).round(2)

# -----------------------------
# Tracking loss simulation
# -----------------------------
tracking_loss = np.random.rand(len(data)) < 0.02

data.loc[tracking_loss, "conversion"] = np.nan
data.loc[tracking_loss, "revenue"] = np.nan

# -----------------------------
# Save dataset
# -----------------------------
data.to_csv("ab_experiment_dataset.csv", index=False)

print("Dataset generated successfully")
print(data.shape)
print(data.dtypes)