/* Generic exact pin check (k4kit/pinning). For S settings with k pins each (node, val in 0..25, or -1 = no pin):
   e0[s] = 1 iff the pins are consistent and injective; drop[s] = 1 iff they are after setting aside at most one pin.
   DROP is exact: a single removal can only help if it removes the first conflicting pin or an earlier pin it
   clashes with, so those (at most three) candidates are retested. */
static int first_conflict(const int *nd, const int *vl, int k, int skip, int *ca, int *cb) {
    int nv[26], vn[26], wn[26], wv[26];
    for (int i = 0; i < 26; i++) { nv[i] = -1; vn[i] = -1; }
    for (int t = 0; t < k; t++) {
        if (t == skip) continue;
        int a = nd[t], b = vl[t];
        if (a < 0 || b < 0) continue;
        int bad = 0; *ca = -1; *cb = -1;
        if (nv[a] >= 0 && nv[a] != b) { bad = 1; *ca = wn[a]; }
        if (vn[b] >= 0 && vn[b] != a) { bad = 1; *cb = wv[b]; }
        if (bad) return t;
        if (nv[a] < 0) { nv[a] = b; wn[a] = t; }
        if (vn[b] < 0) { vn[b] = a; wv[b] = t; }
    }
    return -1;
}
void check(long S, int k, const int *node, const int *val, unsigned char *e0, unsigned char *drop) {
    for (long s = 0; s < S; s++) {
        const int *nd = node + s * k, *vl = val + s * k;
        int ca, cb, x, y;
        int t = first_conflict(nd, vl, k, -1, &ca, &cb);
        e0[s] = (t < 0);
        if (t < 0) { drop[s] = 1; continue; }
        int cand[3] = {t, ca, cb};
        drop[s] = 0;
        for (int q = 0; q < 3 && !drop[s]; q++)
            if (cand[q] >= 0 && first_conflict(nd, vl, k, cand[q], &x, &y) < 0) drop[s] = 1;
    }
}
