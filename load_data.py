import os
import pandas as pd

# Build a path relative to this script's folder (handles spaces in folder names)
base_dir = os.path.dirname(os.path.abspath(__file__))

# Prefer the exact filename you provided, then fall back to common names
candidates = [
    "Capgemini  Infra-All Incidents Opened Today 2025.xlsx",
    "Capgemini  Infra-All Incidents Opened Today 2025.csv",
    "file.xlsx",
    "file.csv",
]

df = None
for name in candidates:
    path = os.path.join(base_dir, name)
    if os.path.exists(path):
        if name.lower().endswith(".xlsx"):
            df = pd.read_excel(path, sheet_name="Page 1")
        else:
            df = pd.read_csv(path)
        break

if df is None:
    names = "', '".join(candidates)
    raise FileNotFoundError(
        f"None of the expected files were found in '{base_dir}': '{names}'.\n"
        "Place your Excel/CSV file in the same folder as this script or update the filename."
    )

# Convert the datetime columns
date_cols = ["Opened", "Created", "Resolve Time"]
for col in date_cols:
    if col in df.columns:
        df[col] = pd.to_datetime(df[col], errors="coerce")

# ============================================
# EXPLORATORY DATA ANALYSIS (EDA)
# ============================================

print("=" * 60)
print("1. BASIC DATASET INFO")
print("=" * 60)
print(f"\nShape: {df.shape[0]} rows x {df.shape[1]} columns")
print(f"\nColumn Names:\n{list(df.columns)}")

print("\n" + "=" * 60)
print("2. DATA TYPES")
print("=" * 60)
print(df.dtypes)

print("\n" + "=" * 60)
print("3. FIRST 5 ROWS")
print("=" * 60)
print(df.head())

print("\n" + "=" * 60)
print("4. MISSING VALUES")
print("=" * 60)
missing = df.isnull().sum()
missing_pct = (df.isnull().sum() / len(df) * 100).round(2)
missing_df = pd.DataFrame({"Missing Count": missing, "Missing %": missing_pct})
print(missing_df[missing_df["Missing Count"] > 0].sort_values("Missing Count", ascending=False))

print("\n" + "=" * 60)
print("5. STATISTICAL SUMMARY (Numeric Columns)")
print("=" * 60)
print(df.describe())

print("\n" + "=" * 60)
print("6. CATEGORICAL COLUMNS ANALYSIS")
print("=" * 60)
categorical_cols = df.select_dtypes(include=["object"]).columns
for col in categorical_cols[:10]:  # Limit to first 10 categorical columns
    print(f"\n--- {col} ---")
    print(f"Unique values: {df[col].nunique()}")
    if df[col].nunique() <= 15:
        print(df[col].value_counts())
    else:
        print(f"Top 10 values:\n{df[col].value_counts().head(10)}")

print("\n" + "=" * 60)
print("7. DATE COLUMNS ANALYSIS")
print("=" * 60)
date_columns = df.select_dtypes(include=["datetime64"]).columns
for col in date_columns:
    print(f"\n--- {col} ---")
    print(f"Min: {df[col].min()}")
    print(f"Max: {df[col].max()}")
    print(f"Range: {df[col].max() - df[col].min()}")
