"""Train the complaint classifier model for the hybrid decision engine."""

import os
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OrdinalEncoder
from sklearn.compose import ColumnTransformer
import joblib

np.random.seed(42)

ISSUE_TYPES = [
    "late_delivery", "missing_delivery", "damaged_item",
    "wrong_item", "cold_food", "quality_issue",
    "partial_order", "billing_error"
]

DECISIONS = ["refund", "deny", "escalate"]

N_SAMPLES = 2000

def generate_training_data(n: int) -> pd.DataFrame:
    rows = []
    for _ in range(n):
        issue = np.random.choice(ISSUE_TYPES)
        refunds = int(np.random.exponential(0.8))
        has_photo = bool(np.random.random() < 0.6)
        rating = round(np.clip(np.random.normal(4.3, 0.6), 1.0, 5.0), 1)

        # Decision logic that the model should learn
        if refunds >= 3:
            decision = "deny"
        elif issue in ("wrong_item", "billing_error"):
            decision = "refund"
        elif issue == "missing_delivery" and not has_photo:
            decision = "escalate"
        elif issue == "damaged_item" and has_photo:
            decision = "refund"
        elif issue == "late_delivery" and refunds == 0:
            decision = "refund"
        elif issue == "late_delivery" and rating < 4.0:
            decision = "refund"
        elif issue in ("cold_food", "quality_issue") and refunds <= 1:
            decision = "refund"
        elif issue == "partial_order":
            decision = "refund" if np.random.random() < 0.7 else "escalate"
        else:
            decision = np.random.choice(DECISIONS, p=[0.4, 0.25, 0.35])

        # Add noise (~5%)
        if np.random.random() < 0.05:
            decision = np.random.choice(DECISIONS)

        rows.append({
            "order_status": issue,
            "refund_history_30d": refunds,
            "handoff_photo": has_photo,
            "courier_rating": rating,
            "decision": decision,
        })
    return pd.DataFrame(rows)


def main():
    print("Generating training data...")
    df = generate_training_data(N_SAMPLES)
    print(f"  {len(df)} samples, distribution: {df['decision'].value_counts().to_dict()}")

    X = df[["order_status", "refund_history_30d", "handoff_photo", "courier_rating"]]
    y = df["decision"]

    preprocessor = ColumnTransformer([
        ("cat", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1), ["order_status"]),
        ("num", "passthrough", ["refund_history_30d", "handoff_photo", "courier_rating"]),
    ])

    pipeline = Pipeline([
        ("prep", preprocessor),
        ("clf", GradientBoostingClassifier(
            n_estimators=150, max_depth=4, learning_rate=0.1, random_state=42
        )),
    ])

    print("Cross-validating...")
    scores = cross_val_score(pipeline, X, y, cv=5, scoring="accuracy")
    print(f"  5-fold CV accuracy: {scores.mean():.1%} (+/- {scores.std():.1%})")

    print("Training final model...")
    pipeline.fit(X, y)

    out_path = os.path.join(os.path.dirname(__file__), "models", "complaint_classifier.pkl")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    joblib.dump(pipeline, out_path)
    print(f"  Saved to {out_path}")

    # Quick sanity check
    test_cases = [
        {"order_status": "wrong_item", "refund_history_30d": 0, "handoff_photo": True, "courier_rating": 4.5},
        {"order_status": "late_delivery", "refund_history_30d": 5, "handoff_photo": True, "courier_rating": 4.0},
        {"order_status": "missing_delivery", "refund_history_30d": 0, "handoff_photo": False, "courier_rating": 4.2},
    ]
    test_df = pd.DataFrame(test_cases)
    preds = pipeline.predict(test_df)
    print("\nSanity checks:")
    for case, pred in zip(test_cases, preds):
        print(f"  {case['order_status']} (refunds={case['refund_history_30d']}) -> {pred}")


if __name__ == "__main__":
    main()
