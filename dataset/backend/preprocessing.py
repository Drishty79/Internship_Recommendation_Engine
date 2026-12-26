
import pandas as pd
from pathlib import Path

# Locate the project folder
project_folder = Path(__file__).resolve().parent.parent

# Locate the internship dataset
file_path = project_folder / "internship_final.xlsx"

# Read Excel file
df = pd.read_excel(file_path)

# Display dataset information
print("\n===== DATASET INFORMATION =====")

print("\nTotal Rows and Columns:")
print(df.shape)

print("\nColumn Names:")
print(df.columns.tolist())

print("\nFirst 5 Internship Records:")
print(df.head())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nDataset Loaded Successfully!")
