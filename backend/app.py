from flask import Flask, request, jsonify, send_from_directory
from pathlib import Path
from urllib.parse import urlsplit
import joblib

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
MODEL_PATH = BASE_DIR / "model" / "phishing_model.pkl"

app = Flask(
    __name__,
    static_folder=str(FRONTEND_DIR),
    static_url_path=""
)

# Load trained machine learning model
model = joblib.load(MODEL_PATH)


@app.route("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/predict", methods=["POST"])
def predict():

    data = request.get_json(silent=True) or {}
    url = data.get("url", "")

    # Validate URL input
    if not isinstance(url, str) or not url.strip():
        return jsonify({
            "error": "Please enter a URL"
        }), 400

    url = url.strip()

    # Validate URL scheme and hostname
    try:
        parsed = urlsplit(url)

        if (
            parsed.scheme.lower() not in ["http", "https"]
            or not parsed.hostname
        ):
            raise ValueError("Invalid URL")

    except ValueError:
        return jsonify({
            "error": "Please enter a valid HTTP or HTTPS URL"
        }), 400

    # Predict URL
    prediction = int(model.predict([url])[0])

    probabilities = model.predict_proba([url])[0]
    classes = list(model.classes_)

    # Calculate phishing probability
    phishing_probability = float(
        probabilities[classes.index(0)]
    )

    # Calculate risk score
    risk_score = round(phishing_probability * 100)

    # Prediction result
    result = "LEGITIMATE" if prediction == 1 else "PHISHING"

    # Threat classification
    if risk_score <= 30:
        threat_level = "LOW"
    elif risk_score <= 69:
        threat_level = "MEDIUM"
    else:
        threat_level = "HIGH"

    return jsonify({
        "url": url,
        "prediction": result,
        "risk_score": risk_score,
        "threat_level": threat_level,
        "message": (
            "Potential phishing URL detected!"
            if risk_score > 30
            else "No strong phishing indicators detected."
        )
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)