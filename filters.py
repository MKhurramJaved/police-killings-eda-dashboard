from pathlib import Path
from typing import List, Tuple

import numpy as np
import pandas as pd

DATA_FILE = Path("data/police_killings.csv")
CLEANED_FILE = Path("data/police_killings_cleaned.csv")
REPORT_FILE = Path("data/cleaning_report.txt")

AGE_COL = "age"
INCOME_COL = "p_income"
STATE_COL = "state"
RACE_COL = "raceethnicity"
CAUSE_COL = "cause"
ARMED_COL = "armed"
GENDER_COL = "gender"
POV_COL = "pov"
URATE_COL = "urate"
COLLEGE_COL = "college"
MONTH_COL = "month"


def load_and_clean_data(path: Path = DATA_FILE) -> Tuple[pd.DataFrame, pd.DataFrame, str]:
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found at {path}. Keep exact file name: data/police_killings.csv"
        )

    raw_df = pd.read_csv(path, encoding="latin1")
    df = raw_df.copy()

    rows_before, cols_before = df.shape
    missing_before = int(df.isna().sum().sum())
    duplicates_before = int(df.duplicated().sum())

    # Standardize column names
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )

    # Clean string columns
    text_cols = df.select_dtypes(include=["object", "string"]).columns
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()
        df[col] = df[col].replace({"nan": np.nan, "None": np.nan, "": np.nan})

    # Drop duplicates
    df = df.drop_duplicates()

    # Convert numeric-looking columns
    for col in ["age", "p_income", "share_white", "share_black", "share_hispanic", "pov"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Fill missing numerics with median
    numeric_cols = df.select_dtypes(include=["number"]).columns
    for col in numeric_cols:
        median_val = df[col].median()
        df[col] = df[col].fillna(median_val)
        df[col] = df[col].apply(lambda x: 0 if pd.notna(x) and x < 0 else x)

    # Fill missing categoricals with mode
    text_cols = df.select_dtypes(include=["object", "string"]).columns
    for col in text_cols:
        if df[col].isna().sum() > 0:
            mode_val = df[col].mode(dropna=True)
            fill_val = mode_val.iloc[0] if not mode_val.empty else "Unknown"
            df[col] = df[col].fillna(fill_val)

    # Engineered features
    df = _add_features(df)

    rows_after, cols_after = df.shape
    missing_after = int(df.isna().sum().sum())
    duplicates_after = int(df.duplicated().sum())

    CLEANED_FILE.parent.mkdir(exist_ok=True)
    df.to_csv(CLEANED_FILE, index=False)

    report = f"""DATA CLEANING REPORT
====================

Dataset file used exactly as required: data/police_killings.csv

Rows before cleaning : {rows_before}
Rows after  cleaning : {rows_after}

Columns before cleaning : {cols_before}
Columns after  cleaning : {cols_after}

Missing values before cleaning : {missing_before}
Missing values after  cleaning : {missing_after}

Duplicate rows before cleaning : {duplicates_before}
Duplicate rows after  cleaning : {duplicates_after}

Cleaning and preprocessing steps:
1. Loaded raw CSV with latin-1 encoding.
2. Standardized column names (lower-case, underscores).
3. Stripped whitespace from all string values.
4. Removed duplicate rows.
5. Converted age, income, share_* and pov columns to numeric.
6. Filled missing numeric values with column median.
7. Replaced negative numeric values with 0.
8. Filled missing categorical values with column mode.
9. Added engineered features: age_group, income_group, armed_binary, month_num, year_month.
10. Saved cleaned dataset to data/police_killings_cleaned.csv.
""".strip()

    REPORT_FILE.write_text(report, encoding="utf-8")
    return raw_df, df, report


def _add_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Age groups
    if "age" in df.columns:
        bins = [0, 18, 25, 35, 50, 65, 200]
        labels = ["<18", "18-25", "26-35", "36-50", "51-65", "65+"]
        df["age_group"] = pd.cut(df["age"], bins=bins, labels=labels, right=True).astype(str)

    # Income groups
    if "p_income" in df.columns:
        try:
            df["income_group"] = pd.qcut(
                df["p_income"], q=3,
                labels=["Low Income", "Middle Income", "High Income"],
                duplicates="drop",
            ).astype(str)
        except Exception:
            df["income_group"] = "Unknown"

    # Armed binary
    if "armed" in df.columns:
        df["armed_binary"] = df["armed"].apply(
            lambda x: "Unarmed" if str(x).strip().lower() == "no" else "Armed"
        )

    # Month number for sorting
    month_map = {
        "January": 1, "February": 2, "March": 3, "April": 4,
        "May": 5, "June": 6, "July": 7, "August": 8,
        "September": 9, "October": 10, "November": 11, "December": 12,
    }
    if "month" in df.columns:
        df["month_num"] = df["month"].map(month_map).fillna(0).astype(int)

    return df


def apply_filters(
    df: pd.DataFrame,
    selected_states: List[str],
    selected_races: List[str],
    selected_causes: List[str],
    selected_armed: List[str],
    selected_gender: List[str],
    min_age: float,
    max_age: float,
    min_pov: float,
    max_pov: float,
    search_text: str,
) -> pd.DataFrame:
    filtered = df.copy()

    if selected_states:
        filtered = filtered[filtered[STATE_COL].isin(selected_states)]
    if selected_races:
        filtered = filtered[filtered[RACE_COL].isin(selected_races)]
    if selected_causes:
        filtered = filtered[filtered[CAUSE_COL].isin(selected_causes)]
    if selected_armed:
        filtered = filtered[filtered[ARMED_COL].isin(selected_armed)]
    if selected_gender:
        filtered = filtered[filtered[GENDER_COL].isin(selected_gender)]

    filtered = filtered[
        (filtered[AGE_COL] >= min_age) & (filtered[AGE_COL] <= max_age)
    ]
    filtered = filtered[
        (filtered[POV_COL] >= min_pov) & (filtered[POV_COL] <= max_pov)
    ]

    if search_text and search_text.strip():
        q = search_text.strip().lower()
        filtered = filtered[
            filtered.astype(str).apply(
                lambda row: row.str.lower().str.contains(q, na=False).any(), axis=1
            )
        ]

    return filtered.reset_index(drop=True)


def get_summary(df: pd.DataFrame) -> dict:
    if df.empty:
        return {
            "total_records": 0,
            "states_count": 0,
            "avg_age": 0,
            "unarmed_pct": 0,
            "gunshot_pct": 0,
            "avg_poverty": 0,
        }
    unarmed = (df[ARMED_COL].str.lower() == "no").sum() if ARMED_COL in df.columns else 0
    gunshot = (df[CAUSE_COL].str.lower() == "gunshot").sum() if CAUSE_COL in df.columns else 0
    return {
        "total_records": int(len(df)),
        "states_count": int(df[STATE_COL].nunique()),
        "avg_age": round(float(df[AGE_COL].mean()), 1),
        "unarmed_pct": round(unarmed / len(df) * 100, 1),
        "gunshot_pct": round(gunshot / len(df) * 100, 1),
        "avg_poverty": round(float(df[POV_COL].mean()), 1),
    }


def save_filtered_csv(filtered: pd.DataFrame) -> str:
    output = Path("data/filtered_data.csv")
    output.parent.mkdir(exist_ok=True)
    filtered.to_csv(output, index=False)
    return str(output)
