import numpy as np

rng = np.random.default_rng(19)
# 130 both pass, 30 candidate-only, 10 baseline-only,
# 30 both fail. Paired synthetic outcomes.
base = np.array([1]*130 + [0]*30 + [1]*10 + [0]*30)
cand = np.array([1]*130 + [1]*30 + [0]*10 + [0]*30)
diff = cand - base
ids = rng.integers(0, len(diff), size=(10000, len(diff)))
resampled = diff[ids].mean(axis=1)
lo, hi = np.quantile(resampled, [0.025, 0.975])
print(f"Base={base.mean():.1%}, candidate={cand.mean():.1%}")
print(f"Paired delta={diff.mean()*100:.1f} pp")
print(f"95% bootstrap CI=[{lo*100:.1f}, {hi*100:.1f}] pp")

# Human reference and simulated model-judge winners.
# Use identity A/B, not the answer's onscreen position.
human = np.array(list("AAABBBABABAB"))
first = np.array(list("AAABBBAAABAA"))  # A then B
# Raw position ("1" or "2") for the B-then-A ordering.
swapped_pos = np.array(list("222111112121"))
swapped = np.where(swapped_pos == "1", "B", "A")

def kappa(a, b):
    observed = np.mean(a == b)
    chance = sum(np.mean(a == label) * np.mean(b == label)
                 for label in ["A", "B"])
    return (observed - chance) / (1 - chance)

consistent = first == swapped
# Route order-dependent pairs to review; do not discard silently.
coverage = np.mean(consistent)
selected = np.mean(first[consistent] == human[consistent])
print(f"Judge-human agreement={np.mean(first == human):.1%}")
print(f"Cohen kappa={kappa(human, first):.3f}")
print(f"Order consistency={coverage:.1%}")
print(f"Agreement on consistent pairs={selected:.1%}")
print(f"Review queue={(~consistent).sum()} of {len(human)}")
assert diff.mean() == 0.1 and lo < diff.mean() < hi
assert 0 < coverage < 1
assert np.sum(consistent) + np.sum(~consistent) == len(human)
# Statistical gain alone does not pass critical safety checks.
critical_candidate = 1
release = lo > 0 and critical_candidate == 0
assert not release
print("Release: BLOCK (critical failure)")
