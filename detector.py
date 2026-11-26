import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

REQUIRED_COLUMNS = ["transaction_id", "timestamp", "customer_id", "category", "amount", "payment_method", "region"]

def prepare_data(df):
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError("Dataset is missing required columns: " + ", ".join(missing))
    out = df.copy()
    out["timestamp"] = pd.to_datetime(out["timestamp"], errors="coerce")
    out["amount"] = pd.to_numeric(out["amount"], errors="coerce")
    out = out.dropna(subset=["timestamp", "amount"])
    if out.empty:
        raise ValueError("No valid transaction rows were found.")
    if (out["amount"] < 0).any():
        raise ValueError("Transaction amount cannot be negative.")
    out["hour"] = out["timestamp"].dt.hour
    out["day_of_week"] = out["timestamp"].dt.dayofweek
    out["log_amount"] = np.log1p(out["amount"])
    out["category_frequency"] = out.groupby("category")["transaction_id"].transform("count")
    out["customer_frequency"] = out.groupby("customer_id")["transaction_id"].transform("count")
    return out

class AnomalyDetector:
    """Unsupervised anomaly detector using Isolation Forest plus explainable business rules."""
    def __init__(self, contamination=0.04, random_state=42):
        self.contamination = contamination
        self.random_state = random_state

    def score(self, df):
        out = prepare_data(df)
        features = out[["log_amount", "hour", "day_of_week", "category_frequency", "customer_frequency"]].astype(float)
        scaler = StandardScaler()
        X = scaler.fit_transform(features)
        model = IsolationForest(
            n_estimators=180, contamination=min(self.contamination, max(0.01, min(0.2, 2 / len(out)))),
            random_state=self.random_state
        )
        labels = model.fit_predict(X)
        raw = -model.decision_function(X)
        lo, hi = float(raw.min()), float(raw.max())
        scores = (raw - lo) / (hi - lo + 1e-9) * 100
        out["anomaly"] = (labels == -1).astype(int)
        out["risk_score"] = np.round(scores, 1)
        median = float(out["amount"].median())
        q1, q3 = out["amount"].quantile([0.25, 0.75])
        iqr = max(float(q3 - q1), 1.0)
        reasons = []
        for _, row in out.iterrows():
            why = []
            if row["amount"] > median + 3 * iqr:
                why.append("Unusually high transaction amount")
            if row["hour"] < 5 or row["hour"] >= 23:
                why.append("Unusual transaction hour")
            if row["customer_frequency"] <= 1:
                why.append("First-seen customer in this dataset")
            if row["category_frequency"] <= max(2, len(out) * 0.02):
                why.append("Rare business category")
            reasons.append("; ".join(why) if why else ("Model detected an unusual pattern" if row["anomaly"] else "Within expected pattern"))
        out["anomaly_reason"] = reasons
        return out
