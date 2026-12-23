def classification_metrics(actual, predicted):
    if len(actual) != len(predicted):
        raise ValueError("length mismatch")
    tp = fp = tn = fn = 0
    for y, p in zip(actual, predicted):
        if y not in (0, 1) or p not in (0, 1):
            raise ValueError("binary labels required")
        tp += y == p == 1
        tn += y == p == 0
        fp += y == 0 and p == 1
        fn += y == 1 and p == 0
    precision = tp/(tp+fp) if tp+fp else 0.0
    recall = tp/(tp+fn) if tp+fn else 0.0
    f1 = 2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0.0
    return (tp, fp, tn, fn), (precision, recall, f1)

counts, scores = classification_metrics(
    [1, 1, 0, 0], [1, 0, 1, 0])
assert counts == (1, 1, 1, 1)
assert scores == (.5, .5, .5)
assert classification_metrics([], [])[1] == (0, 0, 0)
