"""scikit-learn model that estimates mileage reduction (%) when switching E10 -> E20.

There is no public per-vehicle dataset of E20 mileage loss, so the model is trained on a
synthetic dataset generated from published ranges (roughly 1-2% loss for E20-ready engines,
about 4-6% for E10-rated BS6 engines and 7-10% for older carbureted engines).
Treat outputs as estimates, not guarantees.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split

CAT_CODE = {"Bike": 0, "Scooter": 1, "Car": 2}
FEATURES = ["age", "engine_cc", "category", "fuel_injected", "years_vs_e20_ready"]
CURRENT_YEAR = 2026


class MileageModel:
    def __init__(self, seed: int = 42):
        self.seed = seed
        self.model = RandomForestRegressor(n_estimators=150, max_depth=9, random_state=seed)
        self.r2 = None

    # ---- synthetic training data ------------------------------------------
    def _make_data(self, n: int = 5000) -> pd.DataFrame:
        rng = np.random.default_rng(self.seed)
        year = rng.integers(2005, CURRENT_YEAR + 1, n)
        ready = rng.choice([2022, 2023, 2024], n)
        cat = rng.integers(0, 3, n)
        cc = np.where(cat == 0, rng.integers(95, 400, n), np.where(cat == 1, rng.integers(100, 160, n), rng.integers(800, 1700, n)))
        fi = ((year >= 2020) | ((year >= 2012) & (rng.random(n) < 0.4))).astype(int)
        gap = year - ready
        base = np.where(gap >= 0, 1.5, np.where(year >= 2020, 4.5, 7.5))
        red = base + np.where(fi == 1, 0.0, 1.5) - np.where(cat == 2, 0.5, 0.0)
        red += 0.04 * (CURRENT_YEAR - year) + np.where(cc < 125, 0.3, 0.0) + rng.normal(0, 0.35, n)
        return pd.DataFrame({"age": CURRENT_YEAR - year, "engine_cc": cc, "category": cat,
                             "fuel_injected": fi, "years_vs_e20_ready": gap, "reduction": np.clip(red, 0.5, 12)})

    def fit(self):
        df = self._make_data()
        X_tr, X_te, y_tr, y_te = train_test_split(df[FEATURES], df["reduction"], test_size=0.2, random_state=self.seed)
        self.model.fit(X_tr, y_tr)
        self.r2 = float(r2_score(y_te, self.model.predict(X_te)))
        return self

    # ---- inference ----------------------------------------------------------
    @staticmethod
    def features(row, year: int) -> list:
        fi = int("injection" in str(row["fuel_system"]).lower() and year >= 2020)
        return [CURRENT_YEAR - year, int(row["engine_cc"]), CAT_CODE[row["category"]], fi, year - int(row["e20_ready_year"])]

    def predict(self, row, year: int):
        """Returns (mean_reduction_pct, std_across_trees)."""
        X = pd.DataFrame([self.features(row, year)], columns=FEATURES)
        preds = np.array([t.predict(X.values)[0] for t in self.model.estimators_])
        return float(preds.mean()), float(preds.std())

    def predict_all(self, df: pd.DataFrame, year: int) -> dict:
        X = pd.DataFrame([self.features(r, year) for _, r in df.iterrows()], columns=FEATURES)
        return {int(i): round(float(p), 2) for i, p in zip(df["id"], self.model.predict(X))}
