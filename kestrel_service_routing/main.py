
import re
import joblib
import numpy as np
import pandas as pd

from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "routing_model.joblib"

model = joblib.load(MODEL_PATH)

app = FastAPI(
    title="Kestrel Home Service Routing API",
    description="Predicts the appropriate service team for a customer request.",
    version="1.0.0"
)


class ServiceRequest(BaseModel):
    request_text: str = Field(..., min_length=1)
    channel: str = Field(..., min_length=1)
    product_family: str = Field(..., min_length=1)
    warranty_status: str = Field(..., min_length=1)
    source: str = Field(..., min_length=1)


def clean_request_text(text):
    text = str(text)
    text = re.sub(
        r"\[note for automated tools\].*$",
        "",
        text,
        flags=re.IGNORECASE
    )
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def predict_with_reasons(record):
    cleaned_text = clean_request_text(record["request_text"])

    input_df = pd.DataFrame([{
        "request_text_sanitized": cleaned_text,
        "channel": record["channel"],
        "product_family": record["product_family"],
        "warranty_status": record["warranty_status"],
        "source": record["source"]
    }])

    preprocessor = model.named_steps["preprocessor"]
    classifier = model.named_steps["classifier"]

    transformed_input = preprocessor.transform(input_df)
    decision_scores = np.asarray(classifier.decision_function(transformed_input)).ravel()

    predicted_index = int(np.argmax(decision_scores))
    predicted_team = str(classifier.classes_[predicted_index])

    feature_names = preprocessor.get_feature_names_out()

    contributions = np.asarray(
        transformed_input.multiply(
            classifier.coef_[predicted_index]
        ).toarray()
    ).ravel()

    text_indices = np.array([
        index
        for index, name in enumerate(feature_names)
        if name.startswith("text__")
    ])

    strongest_indices = text_indices[
        np.argsort(contributions[text_indices])[-5:][::-1]
    ]

    supporting_terms = [
        feature_names[index].replace("text__", "")
        for index in strongest_indices
        if contributions[index] > 0
    ]

    reasons = []

    if supporting_terms:
        reasons.append(
            "Supporting request terms: " + ", ".join(supporting_terms)
        )
    else:
        reasons.append(
            "The prediction is based on the combined request features."
        )

    reasons.append("Product category: " + record["product_family"])
    reasons.append("Contact channel: " + record["channel"])

    sorted_scores = np.sort(decision_scores)
    margin = float(sorted_scores[-1] - sorted_scores[-2])

    review_status = (
        "Manual review recommended"
        if margin < 0.5
        else "Model prediction available"
    )

    return {
        "predicted_team": predicted_team,
        "reasons": reasons,
        "decision_margin": round(margin, 4),
        "review_status": review_status,
        "note": (
            "Decision margin is an uncalibrated model score, "
            "not a probability. The review threshold is a heuristic."
        )
    }


@app.get("/")
def home():
    return {
        "message": "Kestrel Home Service Routing API is running."
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/predict")
def predict(request: ServiceRequest):
    try:
        return predict_with_reasons(request.model_dump())
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(error)}"
        )
