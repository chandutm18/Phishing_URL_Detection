import pandas as pd
from pathlib import Path

# Import machine learning tools
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

import joblib

# Find project folders
BASE_DIR = Path(__file__).resolve().parent.parent

# Load dataset
dataset_path = BASE_DIR / "dataset" / "PhiUSIIL_Phishing_URL_Dataset.csv"

print("Loading dataset...")

df = pd.read_csv(dataset_path)

# Select URL and label columns
df = df[["URL", "label"]]

# Remove missing values
df = df.dropna()

# Convert URL values into strings
df["URL"] = df["URL"].astype(str)

# Separate input and output
X = df["URL"]
y = df["label"].astype(int)

print("Dataset prepared!")
print("Total URLs:", len(df))

# Split training and testing data
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("Training records:", len(X_train))
print("Testing records:", len(X_test))

# Create machine learning pipeline
model = Pipeline([
    ("tfidf", TfidfVectorizer(
        analyzer="char",
        ngram_range=(3, 5),
        max_features=100000,
        min_df=2
    )),
    ("classifier", LogisticRegression(
        max_iter=1000,
        random_state=42
    ))
])

# Train model
print("\nTraining model...")

model.fit(X_train, y_train)

print("Training completed!")

# Test model
predictions = model.predict(X_test)

# Evaluate performance
accuracy = accuracy_score(y_test, predictions)

print("\nModel Accuracy:", accuracy * 100, "%")

print("\nClassification Report:")
print(classification_report(
    y_test,
    predictions,
    target_names=["Phishing", "Legitimate"]
))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))

# Save trained model
model_folder = BASE_DIR / "model"
model_folder.mkdir(exist_ok=True)

model_path = model_folder / "phishing_model.pkl"

joblib.dump(model, model_path)

print("\nModel saved successfully!")
print("Saved at:", model_path)
