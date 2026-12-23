def chunk_words(text, size, overlap):
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("require 0 <= overlap < size")
    words = text.split()
    out = []
    for start in range(0, len(words), size-overlap):
        end = min(start + size, len(words))
        out.append((start, end, " ".join(words[start:end])))
        if end == len(words):
            break
    return out

assert chunk_words("a b c d e", 3, 1) == [
    (0, 3, "a b c"), (2, 5, "c d e")]
assert chunk_words("", 3, 1) == []
assert chunk_words("x", 3, 0) == [(0, 1, "x")]
try:
    chunk_words("a b", 2, 2)
except ValueError:
    pass
else:
    raise AssertionError("non-progressing stride accepted")
