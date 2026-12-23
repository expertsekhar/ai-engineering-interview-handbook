from sklearn.cluster import KMeans
from sklearn.datasets import make_blobs
from sklearn.metrics import silhouette_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

X, _ = make_blobs(
    n_samples=360, centers=[(-5, -3), (0, 4), (5, -2)],
    cluster_std=0.65, random_state=42
)
X[:, 1] *= 100  # deliberately different units
Xtr, Xte = train_test_split(
    X, test_size=0.25, random_state=42
)
scaler = StandardScaler().fit(Xtr)
A = scaler.transform(Xtr)
B = scaler.transform(Xte)

scores, models = {}, {}
for k in range(2, 6):
    km = KMeans(n_clusters=k, n_init=10, random_state=42)
    labels = km.fit_predict(A)
    scores[k] = silhouette_score(A, labels)
    models[k] = km
    print(f"k={k}: train silhouette={scores[k]:.3f}")

k = max(scores, key=scores.get)
km = models[k]
test_labels = km.predict(B)
assert len(test_labels) == len(B)
assert 2 <= len(set(test_labels)) < len(B)
print("Selected k:", k)
print(f"Test silhouette={silhouette_score(B, test_labels):.3f}")
print("Assigned test rows:", len(test_labels))
centers = scaler.inverse_transform(km.cluster_centers_)
# Sort by feature 1 for display; label IDs are arbitrary.
centers = centers[np.argsort(centers[:, 0])]
print("Centers in original units:")
print(np.round(centers, 1))
