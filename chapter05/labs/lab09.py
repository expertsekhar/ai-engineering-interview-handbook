import numpy as np
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, average_precision_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = make_classification(
    n_samples=1500, n_features=10, n_informative=5,
    weights=[0.88, 0.12], random_state=19
)
tr, hold = train_test_split(
    np.arange(len(y)), test_size=0.4,
    stratify=y, random_state=19
)
va, te = train_test_split(
    hold, test_size=0.5, stratify=y[hold], random_state=19
)
assert not set(tr) & set(va)
assert not set(tr) & set(te)
assert not set(va) & set(te)

model = make_pipeline(
    StandardScaler(), LogisticRegression(max_iter=1000)
).fit(X[tr], y[tr])
pva = model.predict_proba(X[va])[:, 1]

def assess(labels, probs, threshold):
    tn, fp, fn, tp = confusion_matrix(
        labels, probs >= threshold, labels=[0, 1]
    ).ravel()
    cost = 2 * fp + 10 * fn
    return int(cost), tuple(map(int, (tn, fp, fn, tp)))

grid = np.arange(0.05, 1.0, 0.05)
# Choose the smallest cost; choose higher threshold on ties.
best = min(grid, key=lambda t: (assess(y[va], pva, t)[0], -t))
print(f"Selected threshold={best:.2f}")
print(f"Validation cost={assess(y[va], pva, best)[0]}")

pte = model.predict_proba(X[te])[:, 1]
print(f"Test AP={average_precision_score(y[te], pte):.3f}")
for t in (0.5, best):
    cost, matrix = assess(y[te], pte, t)
    print(f"t={t:.2f}: cost={cost}, TN,FP,FN,TP={matrix}")
