import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score, recall_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

# 1. Load the event log and put each ticket's updates in order
events = pd.read_csv("data/raw/incident_event_log.csv", na_values="?", low_memory=False)
events = events[events["incident_state"] != "-100"]
events = events.sort_values(["number", "sys_mod_count"], kind="stable")

# 2. Clues come from the FIRST update, the answer comes from the LAST update
first = events.groupby("number").head(1).set_index("number")
last = events.groupby("number").tail(1).set_index("number")
opened = pd.to_datetime(first["opened_at"], format="%d/%m/%Y %H:%M")

clues = first[["priority", "category", "contact_type", "assignment_group"]].fillna("Unknown")
clues["hour"] = opened.dt.hour.astype(str)
clues["weekday"] = opened.dt.day_name()
missed = (last["made_sla"] == False).astype(int)

# 3. Learn from the oldest 75% of tickets, test on the newest 25%
order = opened.sort_values(kind="stable").index
cut = int(len(order) * 0.75)
train, test = order[:cut], order[cut:]
print(f"Learn from {len(train):,} tickets, test on {len(test):,} newer ones")
print(f"Test tickets that really missed: {missed[test].mean():.1%}")

# 4. Train two models and compare them on tickets they have never seen
models = {
    "Logistic regression": LogisticRegression(max_iter=2000),
    "Random forest": RandomForestClassifier(n_estimators=300, min_samples_leaf=5, random_state=42),
}
for name, model in models.items():
    pipeline = make_pipeline(OneHotEncoder(handle_unknown="ignore", min_frequency=20), model)
    pipeline.fit(clues.loc[train], missed[train])
    risk = pipeline.predict_proba(clues.loc[test])[:, 1]

    # Flag the riskiest 20% of tickets
    flagged = np.zeros(len(risk), dtype=int)
    flagged[np.argsort(-risk, kind="stable")[: int(len(risk) * 0.20)]] = 1

    print(f"\n{name}")
    print(f"  AUC: {roc_auc_score(missed[test], risk):.2f}  (0.50 = guessing, 1.00 = perfect)")
    print(f"  Flagged tickets that really missed: {precision_score(missed[test], flagged):.1%}")
    print(f"  Share of all misses caught: {recall_score(missed[test], flagged):.1%}")