import numpy as np

# Each row is a prompt; each column a candidate completion.
ref = np.array([[0.7, 0.1, -0.2],
                [0.2, 0.6, 0.0],
                [0.0, 0.3, 0.8],
                [0.4, 0.2, 0.0]])
original = ref.copy()
policy = ref.copy()
pairs = np.array([[0, 1, 0], [1, 2, 1], [2, 0, 2]])
rows, chosen, rejected = pairs.T
beta = 0.5

def log_softmax(z):
    shifted = z - z.max(axis=1, keepdims=True)
    return shifted - np.log(np.exp(shifted).sum(
        axis=1, keepdims=True))

def loss_and_grad(z):
    lp = log_softmax(z)
    lr = log_softmax(ref)
    policy_gap = lp[rows, chosen] - lp[rows, rejected]
    ref_gap = lr[rows, chosen] - lr[rows, rejected]
    margin = beta * (policy_gap - ref_gap)
    loss = np.logaddexp(0, -margin).mean()
    # Normalizers cancel within each prompt's log-ratio.
    g = -beta * np.exp(-np.logaddexp(0, margin))
    g /= len(rows)
    grad = np.zeros_like(z)
    np.add.at(grad, (rows, chosen), g)
    np.add.at(grad, (rows, rejected), -g)
    return loss, grad

initial, grad = loss_and_grad(policy)
# Check one analytical gradient via central differences.
eps = 1e-5
delta = np.zeros_like(policy)
delta[0, 1] = eps
fd = (loss_and_grad(policy + delta)[0] -
      loss_and_grad(policy - delta)[0]) / (2 * eps)
assert np.isclose(fd, grad[0, 1], atol=1e-7)

for _ in range(300):
    loss, grad = loss_and_grad(policy)
    policy -= 0.2 * grad

final, _ = loss_and_grad(policy)
before = np.exp(log_softmax(ref))[rows, chosen]
after = np.exp(log_softmax(policy))[rows, chosen]
assert np.array_equal(ref, original)
assert np.array_equal(policy[3], ref[3])
assert np.all(after > before)
assert final < initial
print(f"DPO loss: {initial:.4f} -> {final:.4f}")
print(f"Mean preferred probability: "
      f"{before.mean():.2%} -> {after.mean():.2%}")
print("Numerical gradient check: PASS")
print("Reference and unseen prompt unchanged: PASS")
