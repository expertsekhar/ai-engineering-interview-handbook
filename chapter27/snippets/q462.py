def binary_metrics(actual, predicted):
    if len(actual) != len(predicted):
        raise ValueError("length mismatch")
    tp = fp = tn = fn = 0
    for a, p in zip(actual, predicted):
        if a not in (0, 1) or p not in (0, 1):
            raise ValueError("binary labels only")
        tp += int(a == 1 and p == 1)
        fp += int(a == 0 and p == 1)
        tn += int(a == 0 and p == 0)
        fn += int(a == 1 and p == 0)
    def ratio(n, d):
        return n/d if d else None
    return {"tp": tp, "fp": fp, "tn": tn, "fn": fn,
            "precision": ratio(tp, tp+fp),
            "recall": ratio(tp, tp+fn),
            "f1": ratio(2*tp, 2*tp+fp+fn)}

m = binary_metrics([1, 1, 0, 0], [1, 0, 1, 0])
assert (m["tp"], m["fp"], m["tn"], m["fn"]) == (1,1,1,1)
assert m["precision"] == m["recall"] == m["f1"] == .5
assert binary_metrics([0], [0])["precision"] is None
print("PASS Q462")
