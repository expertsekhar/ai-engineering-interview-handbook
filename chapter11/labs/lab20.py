from collections import Counter

def merge(ids, pair, new_id):
    out, i = [], 0
    while i < len(ids):
        if i+1 < len(ids) and tuple(ids[i:i+2]) == pair:
            out.append(new_id)
            i += 2
        else:
            out.append(ids[i])
            i += 1
    return out

def train(texts, n_merges):
    seqs = [list(s.encode("utf-8")) for s in texts]
    vocab = {i: bytes([i]) for i in range(256)}
    rules = []
    for _ in range(n_merges):
        counts = Counter(pair for ids in seqs
                         for pair in zip(ids, ids[1:]))
        if not counts:
            break
        # Max frequency, then lexicographic tie break.
        pair = min(counts, key=lambda p: (-counts[p], p))
        if counts[pair] < 2:
            break
        new_id = len(vocab)
        vocab[new_id] = vocab[pair[0]] + vocab[pair[1]]
        rules.append((pair, new_id))
        seqs = [merge(ids, pair, new_id) for ids in seqs]
    return vocab, rules

def encode(s, rules):
    ids = list(s.encode("utf-8"))
    for pair, new_id in rules:
        ids = merge(ids, pair, new_id)
    return ids

def decode(ids, vocab):
    return b"".join(vocab[i] for i in ids).decode("utf-8")

if __name__ == "__main__":
    corpus = [
        "AI models learn patterns.",
        "AI models learn language.",
        "Language models learn patterns.",
        "AI models predict language.",
    ]
    vocab, rules = train(corpus, 18)
    vocab2, rules2 = train(corpus, 18)
    assert (vocab, rules) == (vocab2, rules2)
    test = ["AI models learn patterns!",
            "Unseen: caf\u00e9 \u0928\u092e\u0938\u094d\u0924\u0947",
            "", "  spaces\nnew line"]
    for s in test:
        ids = encode(s, rules)
        assert decode(ids, vocab) == s
        assert all(i in vocab for i in ids)
        assert len(ids) <= len(s.encode("utf-8"))
    sample = test[0]
    print("Vocabulary:", len(vocab), "merges:", len(rules))
    print("Before / after:", len(sample.encode("utf-8")),
          len(encode(sample, rules)))
    print("Round-trip and deterministic training: PASS")
    print("Unseen UTF-8 and whitespace recovery: PASS")
