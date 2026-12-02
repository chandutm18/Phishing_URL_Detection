import joblib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

model_path = BASE_DIR / "model" / "phishing_model.pkl"

# Load trained model
model = joblib.load(model_path)

# Test URLs
urls = [
    "https://www.google.com",
    "http://example-login-security.xyz"
]

print("PHISHGUARD MODEL TEST")
print("---------------------")

for url in urls:
    prediction = model.predict([url])[0]

    if prediction == 1:
        print(url, "-> LEGITIMATE")
    else:
        print(url, "-> PHISHING")