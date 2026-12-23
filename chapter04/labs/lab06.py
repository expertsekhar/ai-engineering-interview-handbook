from sklearn.datasets import make_classification
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score, confusion_matrix,
    precision_score, recall_score
)
from sklearn.model_selection import (
    train_test_split, StratifiedKFold, cross_val_score
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = make_classification(
    n_samples=800, n_features=8, n_informative=5,
    n_redundant=1, weights=[0.85, 0.15],
    random_state=42
)
Xtr, Xte, ytr, yte = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42
)
cv = StratifiedKFold(5, shuffle=True, random_state=42)
models = {
    "dummy": DummyClassifier(strategy="prior"),
    "logistic": make_pipeline(
        StandardScaler(), LogisticRegression(max_iter=1000)
    ),
    "forest": RandomForestClassifier(
        n_estimators=100, random_state=42, n_jobs=1
    )
}

scores = {}
for name, model in models.items():
    scores[name] = cross_val_score(
        model, Xtr, ytr, cv=cv,
        scoring="average_precision"
    ).mean()
    print(f"{name}: CV AP={scores[name]:.3f}")

best = max(scores, key=scores.get)
model = models[best].fit(Xtr, ytr)
probs = model.predict_proba(Xte)[:, 1]
pred = (probs >= 0.5).astype(int)
assert len(pred) == len(yte)
print("Selected:", best)
print(f"Test AP={average_precision_score(yte, probs):.3f}")
print(f"Precision={precision_score(yte, pred, zero_division=0):.3f}")
print(f"Recall={recall_score(yte, pred):.3f}")
print("Confusion matrix (actual rows):")
print(confusion_matrix(yte, pred, labels=[0, 1]))
