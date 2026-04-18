import argparse
from pathlib import Path

import pandas as pd

# Default paths (aligned with main.py and report.py)
DATA_FILE = Path("data/sample_expenses.csv")
OUTPUT_DIR = Path("output")
CHART_FILE = OUTPUT_DIR / "chart.png"
REPORT_FILE = OUTPUT_DIR / "report.html"

REQUIRED_COLUMNS = ("date", "description", "amount")
REQUIRED_COLUMNS_DISPLAY = "Date, Description, Amount"


def _clean_expense_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Strip headers are assumed done. Cleans types, text, drops unusable rows.
    Negative amounts = money spent; positive = money received. Zeros are dropped.
    """
    n_loaded = len(df)
    if n_loaded == 0:
        print("Loaded 0 row(s) from CSV.")
        print("0 transaction(s) ready.")
        return df

    # Amount: careful conversion (whitespace, thousands commas, simple currency prefix)
    amt = df["amount"]
    if pd.api.types.is_numeric_dtype(amt):
        amounts = pd.to_numeric(amt, errors="coerce")
    else:
        s = amt.astype("string").str.strip()
        s = s.str.replace(",", "", regex=False)
        s = s.str.replace(r"^[\$£€₹]\s*", "", regex=True)
        s = s.str.strip()
        amounts = pd.to_numeric(s, errors="coerce")
    df = df.assign(amount=amounts)
    df["amount"] = df["amount"].replace([float("inf"), float("-inf")], pd.NA)

    # Dates
    df = df.assign(date=pd.to_datetime(df["date"], errors="coerce", utc=False))

    # Descriptions: strip whitespace; empty or junk -> missing
    desc = df["description"].astype("string").str.strip()
    desc = desc.mask(desc == "")
    desc = desc.mask(desc.str.lower() == "nan")
    df = df.assign(description=desc)

    # Rows missing a usable date, amount, or description
    valid = df["date"].notna() & df["amount"].notna() & df["description"].notna()
    n_bad_fields = int((~valid).sum())
    df = df.loc[valid].copy()

    # Zero amounts are neither expense nor income
    n_before_zero = len(df)
    df = df.loc[df["amount"] != 0].copy()
    n_zero = n_before_zero - len(df)

    # Normalise text for categorisation
    df["description"] = df["description"].str.lower()

    n_removed = n_loaded - len(df)
    print(f"Loaded {n_loaded} row(s) from CSV.")
    if n_removed:
        parts = []
        if n_bad_fields:
            parts.append(f"{n_bad_fields} with invalid or empty date/amount/description")
        if n_zero:
            parts.append(f"{n_zero} with zero amount")
        detail = "; ".join(parts) if parts else "n/a"
        print(f"Removed {n_removed} row(s) that could not be used ({detail}).")
    print(f"{len(df)} transaction(s) ready.")

    return df


def load_expenses(filepath):
    """
    Load CSV expense data and clean it.
    Expects columns: Date, Description, Amount (case-insensitive headers).
    Negative amounts are spending; positive amounts are income; zeros are dropped.
    """
    path = Path(filepath).expanduser()

    if not path.exists():
        print(f"Error: No file found at '{filepath}'. Check the path and try again.")
        return None

    if not path.is_file():
        print(f"Error: '{filepath}' is not a file (for example, it may be a folder).")
        return None

    if path.suffix.lower() != ".csv":
        ext = path.suffix if path.suffix else "(none)"
        print(
            "Error: Expected a CSV file with a .csv extension. "
            f"Got extension '{ext}'."
        )
        return None

    try:
        df = pd.read_csv(path)
    except pd.errors.EmptyDataError:
        print("Error: The CSV file is empty or has no data rows.")
        return None
    except pd.errors.ParserError as e:
        print(
            "Error: That file could not be read as a valid CSV. "
            f"Details: {e}"
        )
        return None
    except UnicodeDecodeError:
        print(
            "Error: Could not decode the file as text. Try saving the CSV as UTF-8."
        )
        return None
    except OSError as e:
        print(f"Error: Could not read the file. {e}")
        return None

    df.columns = df.columns.str.strip().str.lower()
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        missing_labels = ", ".join(m.title() for m in missing)
        found = ", ".join(df.columns.astype(str)) if len(df.columns) else "(none)"
        print(
            "Error: The CSV must include these columns: "
            f"{REQUIRED_COLUMNS_DISPLAY} (names are not case-sensitive)."
        )
        print(f"       Missing: {missing_labels}")
        print(f"       Columns found: {found}")
        return None

    df = _clean_expense_dataframe(df)
    return df


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Load and preview expense CSV data.")
    parser.add_argument(
        "csv_file",
        nargs="?",
        default=None,
        help=f"path to CSV (default: {DATA_FILE})",
    )
    args = parser.parse_args()
    target = Path(args.csv_file) if args.csv_file else DATA_FILE

    df = load_expenses(target)
    if df is not None:
        print(df.head())
