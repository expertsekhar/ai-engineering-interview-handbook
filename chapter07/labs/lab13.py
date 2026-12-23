from copy import deepcopy
import numpy as np
from sklearn.datasets import load_digits
from sklearn.metrics import accuracy_score, log_loss
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

X, y = load_digits(return_X_y=True)
A, B, u, v = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)
T, V, yt, yv = train_test_split(
    A, u, test_size=0.25, stratify=u, random_state=42
)
scaler = StandardScaler().fit(T)
T, V, B = map(scaler.transform, (T, V, B))
classes = np.arange(10)
model = MLPClassifier(
    hidden_layer_sizes=(64, 32), activation="relu",
    solver="adam", alpha=0.001, batch_size=64,
    learning_rate_init=0.003, random_state=42
)

best_loss, best_epoch = float("inf"), 0
best, wait = None, 0
for epoch in range(1, 101):
    model.partial_fit(T, yt, classes=classes)
    val_loss = log_loss(yv, model.predict_proba(V), labels=classes)
    if val_loss < best_loss - 1e-4:
        best_loss, best_epoch = val_loss, epoch
        best, wait = deepcopy(model), 0
    else:
        wait += 1
    if wait >= 8:
        break
assert best is not None
print("Train/validation/test:", len(T), len(V), len(B))
print(f"Stopped at epoch {epoch}; best epoch {best_epoch}")
print(f"Best validation log loss={best_loss:.3f}")
test_proba = best.predict_proba(B)
test_pred = best.predict(B)
assert np.allclose(test_proba.sum(axis=1), 1)
print(f"Test log loss={log_loss(v, test_proba, labels=classes):.3f}")
print(f"Test accuracy={accuracy_score(v, test_pred):.3f}")
