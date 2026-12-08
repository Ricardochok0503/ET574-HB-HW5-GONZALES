"""
data_loader.py
Loading and processing of the UCI Phishing Websites dataset.

Uses Pandas to read/clean the CSV file and NumPy to compute statistics
(correlations, phishing rates) that are later plotted with Matplotlib.
"""

import numpy as np
import pandas as pd

TARGET_COLUMN = "Result"
LABELS = {-1: "Phishing", 1: "Legitimate"}
VALID_VALUES = (-1, 0, 1)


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

        # Normalize header names (remove spaces around them)
        df.columns = [str(c).strip() for c in df.columns]

        if TARGET_COLUMN not in df.columns:
            raise DatasetError(
                f"Column '{TARGET_COLUMN}' not found.\n"
                "Please select the UCI Phishing Websites CSV file."
            )
        if df.shape[1] < 2:
            raise DatasetError("The dataset must contain at least one feature.")

        # Convert everything to numbers; anything invalid becomes NaN
        df = df.apply(pd.to_numeric, errors="coerce")

        # Keep only complete rows whose values are -1, 0 or 1
        valid_mask = df.notna().all(axis=1) & df.isin(VALID_VALUES).all(axis=1)
        valid_mask &= df[TARGET_COLUMN].isin(LABELS.keys())
        self.dropped_rows = int((~valid_mask).sum())
        df = df[valid_mask].astype(int).reset_index(drop=True)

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

    # ------------------------------------------------------------------ #
    # NumPy statistics
    # ------------------------------------------------------------------ #
    def feature_correlations(self):
        """
        Pearson correlation between every feature and the Result column,
        computed with NumPy and sorted by absolute strength.
        Positive -> feature value 1 is associated with legitimate sites.
        """
        y = self.df[TARGET_COLUMN].to_numpy(dtype=float)
        corr = {}
        for name in self.feature_names:
            x = self.df[name].to_numpy(dtype=float)
            # A constant column has no correlation (avoid division by zero)
            if np.std(x) == 0 or np.std(y) == 0:
                corr[name] = 0.0
            else:
                corr[name] = float(np.corrcoef(x, y)[0, 1])
        series = pd.Series(corr)
        return series.reindex(series.abs().sort_values(ascending=False).index)

    def top_features(self, n=10):
        return list(self.feature_correlations().index[:n])

    def phishing_rate_by_value(self, feature):
        """For each value of a feature: number of sites and % that are phishing."""
        if feature not in self.feature_names:
            raise DatasetError(f"Unknown feature: {feature}")
        values = self.df[feature].to_numpy()
        is_phishing = self.df[TARGET_COLUMN].to_numpy() == -1
        rows = []
        for v in np.unique(values):
            mask = values == v
            rows.append(
                {
                    "value": int(v),
                    "count": int(mask.sum()),
                    "phishing_pct": float(np.mean(is_phishing[mask]) * 100.0),
                }
            )
        return pd.DataFrame(rows).set_index("value")

    def correlation_matrix(self, features):
        """Correlation matrix (NumPy) between the given features."""
        data = self.df[features].to_numpy(dtype=float)
        with np.errstate(invalid="ignore", divide="ignore"):
            matrix = np.corrcoef(data, rowvar=False)
        return np.nan_to_num(matrix)
