import pandas as pd

def analyze_dataset(df):

    insights = []

    total_rows = df.shape[0]
    total_columns = df.shape[1]

    missing_values = int(df.isnull().sum().sum())
    duplicates = int(df.duplicated().sum())

    insights.append(
        f"Dataset contains {total_rows} rows and {total_columns} columns."
    )

    if missing_values > 0:
        insights.append(
            f"Found {missing_values} missing values."
        )
    else:
        insights.append(
            "No missing values detected."
        )

    if duplicates > 0:
        insights.append(
            f"Found {duplicates} duplicate records."
        )
    else:
        insights.append(
            "No duplicate records detected."
        )

    numeric_cols = df.select_dtypes(include="number").columns

    for col in numeric_cols[:3]:
        insights.append(
            f"{col}: Average = {round(df[col].mean(),2)}"
        )

    return insights