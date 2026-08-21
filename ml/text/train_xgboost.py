"""
Train XGBoost classifier for disease prediction from symptoms.
"""
import os
import pickle
import json
import numpy as np
import xgboost as xgb
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report


def train_xgboost(X_train, y_train, X_val, y_val, X_test, y_test):
    print("  -> Encoding labels...")
    le = LabelEncoder()
    y_train_enc = le.fit_transform(y_train)
    y_val_enc = le.transform(y_val)
    y_test_enc = le.transform(y_test)

    print("  -> Training XGBoost...")
    model = xgb.XGBClassifier(
        n_estimators=500,
        max_depth=6,
        learning_rate=0.1,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        eval_metric="mlogloss",
        early_stopping_rounds=20,
        n_jobs=-1
    )

    model.fit(
        X_train, y_train_enc,
        eval_set=[(X_val, y_val_enc)],
        verbose=False
    )

    print(f"  -> Best iteration: {model.best_iteration}")

    val_pred = model.predict(X_val)
    val_acc = accuracy_score(y_val_enc, val_pred)
    print(f"  -> Validation Accuracy: {val_acc:.4f}")

    test_pred = model.predict(X_test)
    test_acc = accuracy_score(y_test_enc, test_pred)
    print(f"  -> Test Accuracy: {test_acc:.4f}")

    print("\nClassification Report (Test):")
    print(classification_report(y_test_enc, test_pred, target_names=le.classes_))

    metrics = {
        "val_accuracy": float(val_acc),
        "test_accuracy": float(test_acc),
        "best_iteration": int(model.best_iteration),
        "model_type": "xgboost"
    }

    return model, le, metrics


def save_model(model, le, metrics, model_dir):
    os.makedirs(model_dir, exist_ok=True)
    pickle.dump(model, open(os.path.join(model_dir, "xgboost_model.pkl"), "wb"))
    pickle.dump(le, open(os.path.join(model_dir, "xgboost_le.pkl"), "wb"))
    json.dump(metrics, open(os.path.join(model_dir, "xgboost_metrics.json"), "w"), indent=2)
    print(f"  -> Saved to {model_dir}/xgboost_*")


def main():
    import sys
    sys.path.append(os.path.join(os.path.dirname(__file__), "../.."))
    from ml.text.prepare_dataset import load_dataset

    print("=" * 50)
    print("Loading dataset...")
    X_train, y_train, X_val, y_val, X_test, y_test = load_dataset()

    model_dir = os.path.join(os.path.dirname(__file__), "../../models/text")

    print("\nTraining XGBoost...")
    model, le, metrics = train_xgboost(X_train, y_train, X_val, y_val, X_test, y_test)
    save_model(model, le, metrics, model_dir)

    print("\nXGBoost model trained successfully!")


if __name__ == "__main__":
    main()
