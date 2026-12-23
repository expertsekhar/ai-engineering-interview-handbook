import numpy as np
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import (
    GroupShuffleSplit, GroupKFold, GridSearchCV
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(42)
groups = np.repeat(np.arange(50), 12)
X = rng.normal(size=(len(groups), 6))
effects = rng.normal(0, 2, size=50)
y = (3 * X[:, 0] - 1.5 * X[:, 1]
     + effects[groups] + rng.normal(size=len(groups)))
split = GroupShuffleSplit(
    n_splits=1, test_size=0.2, random_state=42
)
tr, te = next(split.split(X, y, groups))
A, B = X[tr], X[te]
u, v = y[tr], y[te]
g, h = groups[tr], groups[te]
assert not set(g) & set(h)

def search():
    pipe = make_pipeline(StandardScaler(), Ridge())
    return GridSearchCV(
        pipe, {"ridge__alpha": [0.01, 0.1, 1, 10, 100]},
        cv=GroupKFold(3), scoring="neg_mean_absolute_error"
    )

outer_scores = []
for a, b in GroupKFold(4).split(A, u, g):
    assert not set(g[a]) & set(g[b])
    candidate = search().fit(A[a], u[a], groups=g[a])
    error = mean_absolute_error(u[b], candidate.predict(A[b]))
    outer_scores.append(error)
print("Train groups:", len(set(g)), "Test groups:", len(set(h)))
print(f"Nested CV MAE={np.mean(outer_scores):.3f}")

final = search().fit(A, u, groups=g)
dummy = DummyRegressor(strategy="median").fit(A, u)
print("Selected alpha:", final.best_params_["ridge__alpha"])
print(f"Baseline test MAE={mean_absolute_error(v, dummy.predict(B)):.3f}")
print(f"Ridge test MAE={mean_absolute_error(v, final.predict(B)):.3f}")
