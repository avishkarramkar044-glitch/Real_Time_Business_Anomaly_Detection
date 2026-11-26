from flask import Flask, render_template, request, jsonify, send_file, flash, redirect, url_for
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime
from io import BytesIO
import json
from detector import AnomalyDetector, prepare_data, REQUIRED_COLUMNS

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
UPLOAD_DIR = ROOT / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
app = Flask(__name__)
app.secret_key = "change-this-secret-key"
detector = AnomalyDetector()

def load_default_data():
    path = DATA_DIR / "business_transactions.csv"
    return pd.read_csv(path, parse_dates=["timestamp"])

def analyze(df):
    clean = prepare_data(df)
    scored = detector.score(clean)
    return scored

def dashboard_payload(df):
    total = int(len(df))
    anomalies = int((df["anomaly"] == 1).sum())
    normal = total - anomalies
    revenue = float(df["amount"].sum())
    anomaly_revenue = float(df.loc[df["anomaly"] == 1, "amount"].sum())
    daily = (df.assign(date=pd.to_datetime(df["timestamp"]).dt.strftime("%Y-%m-%d"))
             .groupby("date", as_index=False).agg(revenue=("amount","sum"), transactions=("transaction_id","count")))
    categories = (df.groupby("category", as_index=False).agg(transactions=("transaction_id","count"), revenue=("amount","sum"))
                  .sort_values("transactions", ascending=False))
    latest = df.sort_values("timestamp", ascending=False).head(12).copy()
    latest["timestamp"] = pd.to_datetime(latest["timestamp"]).dt.strftime("%d %b %Y, %H:%M")
    records = latest[["transaction_id","timestamp","customer_id","category","amount","payment_method","risk_score","anomaly_reason"]].replace({np.nan: ""}).to_dict("records")
    return {
        "total": total, "anomalies": anomalies, "normal": normal,
        "anomaly_rate": round((anomalies / total * 100) if total else 0, 2),
        "revenue": round(revenue, 2), "anomaly_revenue": round(anomaly_revenue, 2),
        "daily": daily.to_dict("records"), "categories": categories.to_dict("records"),
        "latest": records
    }

def get_current():
    path = UPLOAD_DIR / "active_dataset.csv"
    if path.exists():
        return pd.read_csv(path, parse_dates=["timestamp"])
    return load_default_data()

@app.route("/")
def index():
    try:
        scored = analyze(get_current())
        return render_template("index.html", data=dashboard_payload(scored), filename="active_dataset.csv" if (UPLOAD_DIR/"active_dataset.csv").exists() else "business_transactions.csv")
    except Exception as exc:
        return render_template("error.html", message=str(exc)), 400

@app.route("/api/dashboard")
def api_dashboard():
    scored = analyze(get_current())
    return jsonify(dashboard_payload(scored))

@app.route("/api/stream")
def api_stream():
    # Simulates a live transaction arriving every time the dashboard polls this endpoint.
    df = get_current()
    row = df.sample(1, random_state=None).copy()
    row["transaction_id"] = "LIVE-" + datetime.now().strftime("%H%M%S%f")
    row["timestamp"] = datetime.now().isoformat(timespec="seconds")
    row["amount"] = max(1, float(row.iloc[0]["amount"]) * np.random.uniform(0.7, 1.4))
    scored = analyze(row)
    r = scored.iloc[0].to_dict()
    return jsonify({
        "transaction_id": str(r["transaction_id"]),
        "timestamp": str(r["timestamp"]),
        "amount": round(float(r["amount"]), 2),
        "category": str(r["category"]),
        "anomaly": int(r["anomaly"]),
        "risk_score": round(float(r["risk_score"]), 1),
        "anomaly_reason": str(r["anomaly_reason"])
    })

@app.route("/upload", methods=["POST"])
def upload():
    file = request.files.get("dataset")
    if not file or not file.filename.lower().endswith(".csv"):
        flash("Please select a CSV file.", "danger")
        return redirect(url_for("index"))
    try:
        df = pd.read_csv(file)
        missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
        if missing:
            raise ValueError("Missing required columns: " + ", ".join(missing))
        prepare_data(df)
        df.to_csv(UPLOAD_DIR / "active_dataset.csv", index=False)
        flash(f"Uploaded {len(df):,} transactions successfully.", "success")
    except Exception as exc:
        flash(f"Upload failed: {exc}", "danger")
    return redirect(url_for("index"))

@app.route("/reset")
def reset():
    path = UPLOAD_DIR / "active_dataset.csv"
    if path.exists():
        path.unlink()
    flash("Sample dataset restored.", "success")
    return redirect(url_for("index"))

@app.route("/download-report")
def download_report():
    scored = analyze(get_current())
    report = dashboard_payload(scored)
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        scored.to_excel(writer, index=False, sheet_name="Scored Transactions")
        pd.DataFrame([{
            "total_transactions": report["total"],
            "anomalies": report["anomalies"],
            "anomaly_rate_percent": report["anomaly_rate"],
            "total_revenue": report["revenue"],
            "revenue_in_anomalies": report["anomaly_revenue"]
        }]).to_excel(writer, index=False, sheet_name="Summary")
    output.seek(0)
    return send_file(output, as_attachment=True, download_name="business_anomaly_report.xlsx",
                     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
