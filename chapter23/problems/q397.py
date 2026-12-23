from math import sqrt, isclose

def fit_scaler(train):
    if not train:
        raise ValueError("empty training data")
    mean = sum(train) / len(train)
    variance = sum((x-mean)**2 for x in train)/len(train)
    return mean, sqrt(variance) or 1.0

def transform(values, params):
    mean, scale = params
    return [(x-mean)/scale for x in values]

params = fit_scaler([2, 4, 6])
assert isclose(params[0], 4)
assert isclose(transform([4], params)[0], 0)
assert transform([7], fit_scaler([5, 5])) == [2]
assert transform([], params) == []
