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

# Recognized platform hostnames
TRUSTED_DOMAINS = {
    "instagram.com",
    "facebook.com",
    "google.com",
    "youtube.com",
    "youtu.be",
    "microsoft.com",
    "apple.com",
    "amazon.com",
    "linkedin.com",
    "github.com",
    "wikipedia.org"
}


def is_trusted_domain(hostname):
    hostname = hostname.lower().rstrip(".")

    return any(
        hostname == domain or hostname.endswith("." + domain)
        for domain in TRUSTED_DOMAINS
    )


@app.route("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/predict", methods=["POST"])
def predict():

    data = request.get_json(silent=True) or {}
    url = data.get("url", "")

    # Validate URL input
    if not isinstance(url, str) or not url.strip():
        return jsonify({"error": "Please enter a URL"}), 400

    url = url.strip()

    # Validate URL scheme and hostname
    try:
        parsed = urlsplit(url)

        if (
            parsed.scheme.lower() not in ["http", "https"]
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
        ):
            raise ValueError("Invalid URL")

        hostname = parsed.hostname.encode("idna").decode("ascii").lower()

    except (ValueError, UnicodeError):
        return jsonify({
            "error": "Please enter a valid HTTP or HTTPS URL"
        }), 400

    # Check recognized domain
    trusted_domain = is_trusted_domain(hostname)

    # Machine learning prediction
    prediction = int(model.predict([url])[0])
    probabilities = model.predict_proba([url])[0]
    classes = list(model.classes_)

    phishing_probability = float(
        probabilities[classes.index(0)]
    )

    risk_score = round(phishing_probability * 100)

    ml_result = "LEGITIMATE" if prediction == 1 else "PHISHING"

# Final displayed result
result = "LEGITIMATE" if trusted_domain else ml_result

    # Threat classification
    if risk_score <= 30:
        threat_level = "LOW"
    elif risk_score <= 69:
        threat_level = "MEDIUM"
    else:
        threat_level = "HIGH"

    # Explain possible false positives
    if trusted_domain and result == "PHISHING":
        message = (
if trusted_domain and ml_result == "PHISHING":
    message = (
        "Recognized platform domain. The ML model detected "
        "suspicious patterns, but this may be a false positive. "
        "The safety of the individual page is not verified."
    )
elif trusted_domain:
    message = (
        "Recognized platform domain. Individual page safety "
        "is not guaranteed."
    )
elif ml_result == "PHISHING":
    message = "Potential phishing URL detected!"
else:
    message = "No strong phishing indicators detected."
        )
    elif trusted_domain:
        message = (
            "Recognized platform domain. The ML model did not "
            "detect strong phishing indicators. This does not "
            "guarantee that the page is safe."
        )
    elif result == "PHISHING":
        message = "Potential phishing URL detected!"
    else:
        message = "No strong phishing indicators detected."

    return jsonify({
        "url": url,
        "ml_prediction": ml_result,
        "risk_score": risk_score,
        "threat_level": threat_level,
        "trusted_domain": trusted_domain,
        "message": message
    })


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False
    )