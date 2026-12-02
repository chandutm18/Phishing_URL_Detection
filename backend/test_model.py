import joblib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

model_path = BASE_DIR / "model" / "phishing_model.pkl"

# Load trained model
model = joblib.load(model_path)

# Test URLs
urls = [
    "https://www.google.com",
    "http://example-login-security.xyz",
    "https://www.wikipedia.org",
    "http://secure-account-verify.example"
]

print("PHISHGUARD MODEL TEST")
print("---------------------")

# Get model class positions
classes = list(model.classes_)
phishing_index = classes.index(0)

for url in urls:

    # Predict URL
    prediction = model.predict([url])[0]

    # Calculate phishing probability
    probabilities = model.predict_proba([url])[0]
    risk_score = round(
        probabilities[phishing_index] * 100
    )

    if prediction == 0:
        result = "PHISHING"
    else:
        result = "LEGITIMATE"

    if risk_score <= 30:
        threat = "LOW"
    elif risk_score <= 69:
        threat = "MEDIUM"
    else:
        threat = "HIGH"

    print("\nURL:", url)
    print("Prediction:", result)
    print("Risk Score:", risk_score, "/ 100")
    print("Threat Level:", threat)
    print("---------------------")