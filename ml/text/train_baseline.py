"""
Train baseline text models: Logistic Regression and Random Forest.
"""
import os
import pickle
import json
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import LabelEncoder


def train_logistic_regression(X_train, y_train, X_val, y_val):
    print("  -> Training Logistic Regression...")
    model = LogisticRegression(max_iter=1000, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)

    val_pred = model.predict(X_val)
    acc = accuracy_score(y_val, val_pred)
    print(f"  -> Validation Accuracy: {acc:.4f}")

    le = LabelEncoder()
    le.fit(y_train)

    metrics = {
        "accuracy": float(acc),
        "model_type": "logistic_regression"
    }
    return model, le, metrics


def train_random_forest(X_train, y_train, X_val, y_val):
    print("  -> Training Random Forest...")
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=20,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train, y_train)

    val_pred = model.predict(X_val)
    acc = accuracy_score(y_val, val_pred)
    print(f"  -> Validation Accuracy: {acc:.4f}")

    le = LabelEncoder()
    le.fit(y_train)

    metrics = {
        "accuracy": float(acc),
        "model_type": "random_forest"
    }
    return model, le, metrics


def save_model(model, le, metrics, model_dir, name):
    os.makedirs(model_dir, exist_ok=True)
    pickle.dump(model, open(os.path.join(model_dir, f"{name}_model.pkl"), "wb"))
    pickle.dump(le, open(os.path.join(model_dir, f"{name}_le.pkl"), "wb"))
    json.dump(metrics, open(os.path.join(model_dir, f"{name}_metrics.json"), "w"), indent=2)
    print(f"  -> Saved to {model_dir}/{name}_*")


def main():
    import sys
    sys.path.append(os.path.join(os.path.dirname(__file__), "../.."))
    from ml.text.prepare_dataset import load_dataset

    print("=" * 50)
    print("Loading dataset...")
    X_train, y_train, X_val, y_val, X_test, y_test = load_dataset()

    model_dir = os.path.join(os.path.dirname(__file__), "../../models/text")

    print("\nTraining Logistic Regression...")
    lr_model, lr_le, lr_metrics = train_logistic_regression(X_train, y_train, X_val, y_val)
    save_model(lr_model, lr_le, lr_metrics, model_dir, "logistic_regression")

    print("\nTraining Random Forest...")
    rf_model, rf_le, rf_metrics = train_random_forest(X_train, y_train, X_val, y_val)
    save_model(rf_model, rf_le, rf_metrics, model_dir, "random_forest")

    print("\nEvaluating on Test Set...")
    lr_test_pred = lr_model.predict(X_test)
    rf_test_pred = rf_model.predict(X_test)
    print(f"  LR Test Accuracy:  {accuracy_score(y_test, lr_test_pred):.4f}")
    print(f"  RF Test Accuracy:  {accuracy_score(y_test, rf_test_pred):.4f}")

    print("\nBaseline models trained successfully!")


if __name__ == "__main__":
    main()
