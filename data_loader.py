"""
data_loader.py
Loading and processing of the UCI Phishing Websites dataset.

Uses Pandas to read and clean the CSV file.
"""

import pandas as pd

TARGET_COLUMN = "Result"
LABELS = {-1: "Phishing", 1: "Legitimate"}


class DatasetError(Exception):
    """Raised when a file cannot be used as a Phishing Websites dataset."""


class PhishingDataset:
    """Wraps the Phishing Websites data and exposes analysis helpers."""

    def __init__(self, path):
        self.path = path
        self.dropped_rows = 0
        self.df = self._load(path)

    # ------------------------------------------------------------------ #
    # Loading / cleaning
    # ------------------------------------------------------------------ #
    def _load(self, path):
        try:
            df = pd.read_csv(path)
        except FileNotFoundError:
            raise DatasetError(f"File not found:\n{path}")
        except pd.errors.EmptyDataError:
            raise DatasetError("The selected file is empty.")
        except pd.errors.ParserError as e:
            raise DatasetError(f"The file is not a valid CSV:\n{e}")
        except UnicodeDecodeError:
            raise DatasetError("The file is not a text CSV file.")

        if TARGET_COLUMN not in df.columns:
            raise DatasetError(
                f"Column '{TARGET_COLUMN}' not found.\n"
                "Please select the UCI Phishing Websites CSV file."
            )

        # Convert everything to numbers and remove incomplete rows
        df = df.apply(pd.to_numeric, errors="coerce")
        before = len(df)
        df = df.dropna().astype(int)
        self.dropped_rows = before - len(df)

        if df.empty:
            raise DatasetError("No valid rows were found in the file.")
        return df

    # ------------------------------------------------------------------ #
    # Basic information
    # ------------------------------------------------------------------ #
    @property
    def feature_names(self):
        return [c for c in self.df.columns if c != TARGET_COLUMN]

    def class_counts(self):
        """Number of websites per class (Phishing / Legitimate)."""
        counts = self.df[TARGET_COLUMN].value_counts()
        return pd.Series(
            {LABELS[k]: int(counts.get(k, 0)) for k in sorted(LABELS)}
        )

    def summary(self):
        counts = self.class_counts()
        total = len(self.df)
        return {
            "rows": total,
            "features": len(self.feature_names),
            "phishing": int(counts["Phishing"]),
            "legitimate": int(counts["Legitimate"]),
            "phishing_pct": 100.0 * counts["Phishing"] / total,
            "dropped_rows": self.dropped_rows,
        }
