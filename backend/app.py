from flask import Flask, request, jsonify, send_from_directory
from pathlib import Path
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

    if not isinstance(url, str) or not url.strip():
        return jsonify({"error": "Please enter a URL"}), 400

    url = url.strip()

    if not url.startswith(("http://", "https://")):
        return jsonify({
            "error": "URL must start with http:// or https://"
        }), 400

    prediction = int(model.predict([url])[0])
    probabilities = model.predict_proba([url])[0]
    classes = list(model.classes_)

    confidence = float(
        probabilities[classes.index(prediction)] * 100
    )

    result = "LEGITIMATE" if prediction == 1 else "PHISHING"

    return jsonify({
        "url": url,
        "prediction": result,
        "confidence": round(confidence, 2)
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
