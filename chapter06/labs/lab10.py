import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from tempfile import TemporaryDirectory
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

rng = np.random.default_rng(42)
n = 800
wait = rng.gamma(2, 5, n)
prior = rng.poisson(2, n).astype(float)
channel = rng.choice(["email", "web", "phone"], n).astype(object)
score = -2.5 + 0.12 * wait + 0.28 * prior
score += 0.6 * (channel == "phone")
y = rng.binomial(1, 1 / (1 + np.exp(-score)))
X = pd.DataFrame({
    "wait_hours": wait, "prior_cases": prior, "channel": channel
})
X.loc[rng.choice(n, 50, replace=False), "wait_hours"] = np.nan
X.loc[rng.choice(n, 30, replace=False), "channel"] = np.nan

A, B, u, v = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42
)
B = B.copy()
B.loc[B.index[0], "channel"] = "new_chat"

numeric = make_pipeline(
    SimpleImputer(strategy="median"), StandardScaler()
)
categorical = make_pipeline(
    SimpleImputer(strategy="constant", fill_value="missing"),
    OneHotEncoder(handle_unknown="ignore")
)
prep = ColumnTransformer([
    ("num", numeric, ["wait_hours", "prior_cases"]),
    ("cat", categorical, ["channel"])
])
model = make_pipeline(prep, LogisticRegression(max_iter=1000))
model.fit(A, u)
probs = model.predict_proba(B)[:, 1]
assert np.isfinite(probs).all()
names = model[0].get_feature_names_out()
assert not any("new_chat" in name for name in names)
assert "cat__channel_missing" in names
print("Features:", ", ".join(names[:2]))
for i in (2, 4):
    print(" ", ", ".join(names[i:i+2]))
print(f"Test AP={average_precision_score(v, probs):.3f}")
print(f"Positive prevalence={v.mean():.3f}")
print("Unseen category scored:", np.isfinite(probs[0]))

with TemporaryDirectory() as d:
    path = Path(d) / "model.joblib"
    joblib.dump(model, path)
    loaded = joblib.load(path)  # trusted local artifact only
    np.testing.assert_allclose(
        probs, loaded.predict_proba(B)[:, 1]
    )
print("Reloaded prediction parity: PASS")
