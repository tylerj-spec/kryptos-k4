#!/usr/bin/env python3
"""R133 simulation: plants (pairs in depth) and nulls (pairs not in depth), the four-input pipeline and its scoring.
Used by the gate (fresh books) and, before registration, by the development dry run (development texts)."""
import depth133 as D

POS = list(range(21, 34)) + list(range(63, 74))   # 24 protocol positions (0-based); positions only, no letters
N = 97
KEYTYPES = ("uniform", "english", "periodic")
INDEP = ("uniform", "english_two_windows", "english_offset", "periodic")


def window(rng, texts, n=N):
    """A 97-letter window from one text chosen uniformly from the list (windows never cross a text boundary)."""
    text = rng.choice(texts)
    o = rng.randrange(0, len(text) - n + 1)
    return text[o:o + n]


def make_key(rng, kind, srcK):
    if kind == "uniform":
        return "".join(rng.choice(D.AZ) for _ in range(N))
    if kind == "english":
        return window(rng, srcK)
    if kind == "periodic":
        kw = "".join(rng.choice(D.AZ) for _ in range(rng.randint(5, 12)))
        return (kw * N)[:N]
    raise ValueError(kind)


def make_items(rng, srcA, srcB, srcK, n_plants, n_perm, n_indep):
    convs = D.conventions()
    items = []
    for i in range(n_plants):
        cv = rng.choice(convs); p4, p5 = window(rng, srcA), window(rng, srcB); kind = KEYTYPES[i % 3]
        k = make_key(rng, kind, srcK)
        items.append(dict(kind="plant", sub=kind, conv=cv, p4=p4, p5=p5,
                          c4=D.encipher(p4, k, cv), c5=D.encipher(p5, k, cv)))
    for i in range(n_perm):
        cv = rng.choice(convs); p4, p5 = window(rng, srcA), window(rng, srcB); kind = KEYTYPES[i % 3]
        k = make_key(rng, kind, srcK)
        c5 = list(D.encipher(p5, k, cv)); rng.shuffle(c5)
        items.append(dict(kind="null", sub="perm_" + kind, conv=cv, p4=p4, p5=p5,
                          c4=D.encipher(p4, k, cv), c5="".join(c5)))
    for i in range(n_indep):
        cv = rng.choice(convs); p4, p5 = window(rng, srcA), window(rng, srcB); kind = INDEP[i % 4]
        if kind == "uniform":
            k4, k5 = make_key(rng, "uniform", srcK), make_key(rng, "uniform", srcK)
        elif kind == "english_two_windows":
            k4, k5 = make_key(rng, "english", srcK), make_key(rng, "english", srcK)
        elif kind == "english_offset":
            t = rng.choice(srcK); o = rng.randrange(0, len(t) - N - 200); s = rng.randint(1, 200)
            k4, k5 = t[o:o + N], t[o + s:o + s + N]
        else:
            k4, k5 = make_key(rng, "periodic", srcK), make_key(rng, "periodic", srcK)
        items.append(dict(kind="null", sub="indep_" + kind, conv=cv, p4=p4, p5=p5,
                          c4=D.encipher(p4, k4, cv), c5=D.encipher(p5, k5, cv)))
    rng.shuffle(items)
    for j, it in enumerate(items):
        it["id"] = f"I{j:03d}"
    return items


def solver_rows(items):
    rows = []
    for it in items:
        for lab, cname, xname, letters, conv in D.depth_inputs(it["c4"], it["c5"]):
            rows.append((f"{it['id']}__{lab}", letters, xname))
    return rows


def score(items, res):
    """Per item: best total over its four inputs, the arg-max input, witness validity, pair-correct letters and the
    protocol-position agreement max(agree(A), agree(B)) with the item's true p4 (synthetic truth only)."""
    out = []
    for it in items:
        runs = []
        for lab, cname, xname, letters, conv in D.depth_inputs(it["c4"], it["c5"]):
            b = res[f"{it['id']}__{lab}"]["best"]
            runs.append(dict(label=lab, x=xname, letters=letters, total=b["total"], A=b["plaintext"], B=b["key"],
                             convention=b["convention"]))
        top = max(runs, key=lambda r: (r["total"], r["label"]))
        A, B, p4, p5 = top["A"], top["B"], it["p4"], it["p5"]
        pair = sum((a, b) in ((x, y), (y, x)) for a, b, x, y in zip(A, B, p4, p5))
        agree = max(sum(A[i] == p4[i] for i in POS), sum(B[i] == p4[i] for i in POS))
        op, P, C, K = it["conv"]
        out.append(dict(id=it["id"], kind=it["kind"], sub=it["sub"], conv=D.conv_name(it["conv"]),
                        true_label=f"C{C}_X{P}", top_label=top["label"], best_total=round(top["total"], 4),
                        totals={r["label"]: round(r["total"], 4) for r in runs},
                        witnesses_ok=all(D.witness(r["letters"], r["x"], r["A"], r["B"]) and r["convention"] == f"{r['x']}_VARB"
                                         for r in runs),
                        pair_correct=pair, protocol_agreement=agree))
    return out
