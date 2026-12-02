import pandas as pd
from pathlib import Path

# Find the dataset file
project_folder = Path(__file__).resolve().parent.parent

dataset_path = project_folder / "dataset" / "PhiUSIIL_Phishing_URL_Dataset.csv"

# Read the CSV file
print("Loading dataset...")

df = pd.read_csv(dataset_path)

# Display dataset information
print("\nDataset loaded successfully!")

print("\nDataset shape:")
print(df.shape)

print("\nColumn names:")
print(df.columns.tolist())

print("\nFirst five rows:")
print(df.head())

print("\nDataset information:")
print(df.info())

print("\nMissing values:")
print(df.isnull().sum())