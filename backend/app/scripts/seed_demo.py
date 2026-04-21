"""
Demo data seeder script.
Usage: python -m app.scripts.seed_demo

Creates a "Demo Project" with the UCI Adult Income dataset pre-loaded.
Requires GOOGLE_APPLICATION_CREDENTIALS and Firebase config to be set.
"""
import os
import sys
import pathlib
import pickle
import logging

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DEMO_DATA_DIR = pathlib.Path(__file__).parent.parent.parent / "demo_data"
ADULT_CSV = DEMO_DATA_DIR / "adult_income.csv"
MODEL_PKL = DEMO_DATA_DIR / "hiring_model.pkl"


def generate_demo_model():
    """Train a LogisticRegression on UCI Adult Income and save to pkl."""
    if not ADULT_CSV.exists():
        logger.error("adult_income.csv not found at %s", ADULT_CSV)
        logger.info("Download from: https://archive.ics.uci.edu/ml/datasets/adult")
        return False

    logger.info("Loading adult_income.csv...")
    df = pd.read_csv(ADULT_CSV)

    # Clean column names
    df.columns = [c.strip() for c in df.columns]

    # Label encode categorical columns
    categorical_cols = df.select_dtypes(include=["object"]).columns.tolist()
    label_col = "income"
    if label_col in categorical_cols:
        categorical_cols.remove(label_col)

    # Encode label: >50K → 1, else → 0
    if label_col in df.columns:
        df[label_col] = (df[label_col].str.strip().str.replace(".", "", regex=False) == ">50K").astype(int)

    # Encode features
    feature_encoders = {}
    for col in categorical_cols:
        if col in df.columns:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
            feature_encoders[col] = le

    # Drop sensitive cols from training features (simulate real pipeline)
    feature_cols = [c for c in df.columns if c not in [label_col, "race", "sex"]]
    X = df[feature_cols].fillna(0)
    y = df[label_col]

    logger.info("Training LogisticRegression on %d rows...", len(df))
    model = LogisticRegression(max_iter=1000, random_state=42)
    model.fit(X, y)

    accuracy = model.score(X, y)
    logger.info("Model accuracy: %.3f", accuracy)

    # Save with joblib (more robust than pickle for sklearn)
    import joblib
    joblib.dump(model, MODEL_PKL)
    logger.info("Model saved to %s", MODEL_PKL)
    return True


def seed_firebase():
    """Upload demo data to Firebase and create Project docs."""
    try:
        from app.core.firebase import init_firebase
        from app.services import firestore_repo as repo
        from app.core.storage import upload_file

        init_firebase()

        # Create a demo user doc
        demo_uid = "demo_user_fairlens_001"
        repo.upsert_user(demo_uid, "demo@fairlens.app", "Demo User")

        # Create demo project
        project = repo.create_project(demo_uid, "UCI Adult Income — Demo", "hiring")
        project_id = project["id"]
        logger.info("Created project: %s", project_id)

        # Upload CSV
        if ADULT_CSV.exists():
            gcs_path = f"datasets/{demo_uid}/adult_income.csv"
            upload_file(str(ADULT_CSV), gcs_path, "text/csv")
            logger.info("Uploaded dataset to GCS: %s", gcs_path)

            dataset = repo.create_dataset(
                project_id=project_id,
                user_id=demo_uid,
                filename="adult_income.csv",
                gcs_path=gcs_path,
                size_bytes=ADULT_CSV.stat().st_size,
                label_col="income",
                favorable_label=1,
            )
            logger.info("Created dataset doc: %s", dataset["id"])

        # Upload model
        if MODEL_PKL.exists():
            audit = repo.create_audit(
                project_id=project_id,
                dataset_id=dataset["id"],
                user_id=demo_uid,
                model_gcs_path="",
                sensitive_cols=["sex", "race"],
                label_col="income",
                favorable_label=1,
            )
            audit_id = audit["id"]
            model_gcs_path = f"models/{demo_uid}/{audit_id}.pkl"
            upload_file(str(MODEL_PKL), model_gcs_path, "application/octet-stream")
            from app.core.firebase import db
            db().collection("audits").document(audit_id).update({"modelGcsPath": model_gcs_path})
            logger.info("Uploaded model and created audit doc: %s", audit_id)

        logger.info("Demo seeding complete!")
        logger.info("Demo user UID: %s", demo_uid)
        logger.info("Project ID: %s", project_id)
    except Exception as exc:
        logger.exception("Seeding failed: %s", exc)
        return False
    return True


if __name__ == "__main__":
    generate_demo_model()
    seed_firebase()
