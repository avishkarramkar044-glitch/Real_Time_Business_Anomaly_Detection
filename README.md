# Real-Time Business Anomaly Detection System

A beginner-friendly major Data Analytics project with a Flask web dashboard. It analyzes business transactions, detects unusual patterns using **Isolation Forest**, explains suspicious rows with simple business rules, and displays KPI cards, charts, recent transactions, and a simulated live transaction feed.

> **Important:** This is an educational decision-support demo. The live feed simulates incoming transactions from the sample dataset; it is not connected to a bank, payment gateway, or production POS system. An anomaly is a review flag, not proof of fraud.

## Features

- Interactive web dashboard with KPI cards and revenue/category charts
- Unsupervised anomaly detection using Scikit-learn Isolation Forest
- Risk score from 0–100 and human-readable reason hints
- 1,800-row synthetic business transaction dataset with injected unusual cases
- Upload your own CSV dataset and restore the sample dataset
- Simulated live transaction monitor (polls every 5 seconds)
- Export scored transactions and summary to Excel
- Data validation and beginner-friendly project structure

## Technology stack

Python, Pandas, NumPy, Scikit-learn, Flask, HTML, CSS, JavaScript, Chart.js.

## Run on Windows (PowerShell or CMD)

1. Extract the ZIP file.
2. Open the extracted `Real_Time_Business_Anomaly_Detection` folder in VS Code.
3. Open Terminal in VS Code.
4. Create a virtual environment:

   ```powershell
   py -m venv venv
   ```

5. Activate it in PowerShell:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt instead:

   ```cmd
   venv\Scripts\activate.bat
   ```

6. Install libraries:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

7. Start the website:

   ```powershell
   python app.py
   ```

8. Open this address in Chrome:

   `http://127.0.0.1:5000`

Press `Ctrl + C` in the terminal to stop the server.

## Dataset format for upload

Upload a CSV with these required columns:

| Column | Meaning | Example |
|---|---|---|
| transaction_id | Unique transaction reference | TXN-000001 |
| timestamp | Date and time | 2026-11-01 13:25:00 |
| customer_id | Customer reference | CUST-001 |
| category | Business category | Electronics |
| amount | Transaction amount | 2500.00 |
| payment_method | Payment channel | UPI |
| region | Sales region | West |

The app calculates time, customer/category frequency and log amount features. Do not upload sensitive customer information.

## How anomaly detection works

1. Validate and clean the transaction data.
2. Create features: log transaction amount, hour, day of week, customer frequency, and category frequency.
3. Standardize features.
4. Fit an Isolation Forest model to separate unusual patterns from common patterns.
5. Mark unusual records and calculate a relative risk score.
6. Add explainability hints such as unusually high amount or unusual transaction hour.

The model is trained on the dataset currently being analyzed. For a real production system, train on historical normal data, persist the model and scaler, monitor drift, tune thresholds with labeled examples, and integrate a secure transaction stream.

## Project structure

```text
Real_Time_Business_Anomaly_Detection/
├── app.py
├── detector.py
├── generate_data.py
├── requirements.txt
├── README.md
├── data/
│   └── business_transactions.csv
├── models/
├── templates/
│   ├── index.html
│   └── error.html
├── static/
│   ├── css/style.css
│   └── js/dashboard.js
└── uploads/                 # created automatically
```

## Suggested major-project extensions

- Connect a Kafka/RabbitMQ stream or a payment sandbox
- Add login/roles and audit logs
- Add a model comparison page (Isolation Forest, Local Outlier Factor, One-Class SVM)
- Add explainability with SHAP for a supervised model
- Add alert notifications and configurable thresholds
- Add time-series forecasting to compare actual vs expected sales

## Academic note

You can describe this as a **Real-Time Business Transaction Anomaly Detection and Analytics Dashboard**. Be transparent in your report that the streaming feed is simulated and the dataset is synthetic. Do not claim production deployment or real fraud prevention.
