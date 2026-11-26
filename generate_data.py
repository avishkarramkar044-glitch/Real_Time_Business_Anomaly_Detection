import csv, random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)
ROOT = Path(__file__).resolve().parent
out = ROOT / "data" / "business_transactions.csv"
categories = ["Electronics", "Grocery", "Clothing", "Home", "Beauty", "Sports", "Books", "Services"]
methods = ["UPI", "Card", "Net Banking", "Wallet", "Cash"]
regions = ["West", "North", "South", "East", "Central"]
customers = [f"CUST-{i:04d}" for i in range(1, 181)]
start = datetime.now() - timedelta(days=29)
rows = []
for i in range(1800):
    category = random.choice(categories)
    typical = {"Electronics": 3200, "Grocery": 650, "Clothing": 1500, "Home": 2100, "Beauty": 850, "Sports": 1800, "Books": 450, "Services": 1200}[category]
    amount = max(50, random.lognormvariate(0, 0.48) * typical)
    ts = start + timedelta(minutes=random.randint(0, 29*24*60))
    # Deliberately inject suspicious transactions for testing.
    if i % 47 == 0:
        amount *= random.uniform(7, 14)
        ts = ts.replace(hour=random.choice([1, 2, 3, 23]))
    rows.append([f"TXN-{i+1:06d}", ts.isoformat(timespec="seconds"), random.choice(customers),
                 category, round(amount, 2), random.choice(methods), random.choice(regions)])
with out.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["transaction_id","timestamp","customer_id","category","amount","payment_method","region"])
    writer.writerows(rows)
print(f"Created {len(rows)} sample transactions at {out}")
