/* R143 exact pin check (C core). For each route-order ro (R), side (0: CA free, 1: PA free), fixed alphabet F (4),
   op (3: VIG, VARB, BEAU), key-rank convention cv (2), keyword+phase kp (25): build the 24 pins and test
   consistency + injectivity (E0) and, after setting aside one published letter, again (DROP).
   Counts are accumulated per (side, F, op, cv, kp) = 1,200 cells per mode. Counts only. */
#include <string.h>
static int ok_pins(const int *nd, const int *vl, int n, int skip, int *ca, int *cb) {
    int nv[26], vn[26], who_n[26], who_v[26];
    for (int i = 0; i < 26; i++) { nv[i] = -1; vn[i] = -1; }
    for (int t = 0; t < n; t++) {
        if (t == skip) continue;
        int a = nd[t], b = vl[t];
        int bad = 0; *ca = -1; *cb = -1;
        if (nv[a] >= 0 && nv[a] != b) { bad = 1; *ca = who_n[a]; }
        if (vn[b] >= 0 && vn[b] != a) { bad = 1; *cb = who_v[b]; }
        if (bad) return t;
        if (nv[a] < 0) { nv[a] = b; who_n[a] = t; }
        if (vn[b] < 0) { vn[b] = a; who_v[b] = t; }
    }
    return -1;
}
static int drop_ok(const int *nd, const int *vl, int n) {
    int ca, cb;
    int t = ok_pins(nd, vl, n, -1, &ca, &cb);
    if (t < 0) return 1;
    int cand[3] = {t, ca, cb};
    for (int k = 0; k < 3; k++) {
        if (cand[k] < 0) continue;
        int x, y;
        if (ok_pins(nd, vl, n, cand[k], &x, &y) < 0) return 1;
    }
    return 0;
}
/* J, T: R x 24 (ciphertext index and key index per published position); KT: 25 x 2 x 4 x 97; FINV: 4 x 26;
   ct: 97 letters 0-25; p: 24 letters 0-25. out_e0, out_drop: 1,200 ints each (side, F, op, cv, kp). */
void run(int R, const int *J, const int *T, const int *KT, const int *FINV, const int *ct, const int *p,
         long *out_e0, long *out_drop, int ro_only, int cell_only) {
    int nd[24], vl[24];
    for (int ro = 0; ro < R; ro++) {
        if (ro_only >= 0 && ro != ro_only) continue;
        int c[24], ti[24];
        for (int i = 0; i < 24; i++) { c[i] = ct[J[ro * 24 + i]]; ti[i] = T[ro * 24 + i]; }
        for (int side = 0; side < 2; side++) for (int F = 0; F < 4; F++) for (int op = 0; op < 3; op++)
        for (int cv = 0; cv < 2; cv++) for (int kp = 0; kp < 25; kp++) {
            int cell = (((side * 4 + F) * 3 + op) * 2 + cv) * 25 + kp;
            if (cell_only >= 0 && cell != cell_only) continue;
            const int *kt = KT + ((kp * 2 + cv) * 4 + F) * 97;
            for (int i = 0; i < 24; i++) {
                int k = kt[ti[i]], P = FINV[F * 26 + p[i]], C = FINV[F * 26 + c[i]];
                if (side == 0) {            /* CA free: CA[node] = c */
                    int x = op == 0 ? P + k : (op == 1 ? P - k : k - P);
                    nd[i] = ((x % 26) + 26) % 26; vl[i] = c[i];
                } else {                    /* PA free: PA^-1(p) = value */
                    int x = op == 0 ? C - k : (op == 1 ? C + k : k - C);
                    nd[i] = p[i]; vl[i] = ((x % 26) + 26) % 26;
                }
            }
            int a, b;
            if (ok_pins(nd, vl, 24, -1, &a, &b) < 0) out_e0[cell]++;
            if (drop_ok(nd, vl, 24)) out_drop[cell]++;
        }
    }
}
