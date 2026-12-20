// WPT: parallel tempering with dictionary word-insertion moves over two unknown permutations A, B linked by
//   A[(P_i + alpha_i) mod 26] - B[(C_i + beta_i) mod 26] = d_i  (mod 26)          for every position i.
// Decryption: P_i = Ainv[(B[(C_i + beta_i) % 26] + d_i) % 26] - alpha_i.
// Two-free-alphabet (Quagmire IV, key given): alpha = beta = 0, d_i = -k_i; A = plaintext-alphabet positions,
// B = cipher-alphabet positions. RX2-O two-rotor (structure given): alpha = s1, beta = s2, d = s1 - s2,
// A = W1, B = W2^-1, on contact indices.
// SYNTHETIC / DEVELOPMENT ONLY. Reads no K4 file and no published letters. R138 frozen source (Claude, 20 Dec 2026).
// Extra args: 13 pgibbs, 14 gibbs temperature, 15 freeze (0 none, 1 A given, 2 B given), 16 init from columns 7/8.
// Objective check: args quad words in out objcheck - - - lambda (... ignored); columns 7/8 hold the true A and B.
// Input line: id \t ct(contact indices as A-Z) \t alpha(csv) \t beta(csv) \t d(csv) \t pmap(26 letters: contact->letter) \t seed
// Args: quad.f32 words.tsv in out replicas sweeps Tmin Tmax lambda pword minlen maxlen
#include <bits/stdc++.h>
using namespace std;
static vector<float> Q;
struct Node { int nx[26]; float lp; };
static vector<Node> trie;
static vector<vector<string>> bylen(32);
static vector<vector<double>> cumw(32);
static void load_words(const char *path, int minlen, int maxlen) {
    trie.assign(1, Node{}); memset(trie[0].nx, -1, sizeof trie[0].nx); trie[0].lp = -1e30f;
    ifstream f(path); string w; double ex, ed;
    while (f >> w >> ex >> ed) {
        if (ex < -1e90 || w.size() > 24) continue;
        int u = 0;
        for (char ch : w) { int c = ch - 'A'; if (trie[u].nx[c] < 0) { trie[u].nx[c] = trie.size(); Node nd; memset(nd.nx, -1, sizeof nd.nx); nd.lp = -1e30f; trie.push_back(nd); } u = trie[u].nx[c]; }
        trie[u].lp = max(trie[u].lp, (float)ex);
        if ((int)w.size() >= minlen && (int)w.size() <= maxlen) {
            bylen[w.size()].push_back(w);
            double wt = pow(10.0, ex);  // ex is log10 probability
            cumw[w.size()].push_back((cumw[w.size()].empty() ? 0 : cumw[w.size()].back()) + wt);
        }
    }
}
static double wordscore(const int *p, int n) {
    static vector<double> dp; dp.assign(n + 1, -1e30); dp[0] = 0;
    for (int i = 0; i < n; i++) {
        if (dp[i] < -1e29) continue;
        dp[i + 1] = max(dp[i + 1], dp[i] - 7);
        int u = 0;
        for (int j = i; j < n && j < i + 24; j++) { u = trie[u].nx[p[j]]; if (u < 0) break; if (trie[u].lp > -1e29) dp[j + 1] = max(dp[j + 1], dp[i] + trie[u].lp); }
    }
    return dp[n];
}
static inline int md(int x) { x %= 26; return x < 0 ? x + 26 : x; }
struct Prob { int n; vector<int> c, al, be, d; int pmap[26], pinv[26]; };
struct Rep { int A[26], Ai[26], B[26]; vector<int> p; double sc, q, w; };
static double lam, pgibbs, gtemp; static int freeze, initmode;
static void decrypt(const Prob &pr, Rep &r) {
    r.p.resize(pr.n);
    for (int i = 0; i < pr.n; i++) {
        int v = md(r.B[md(pr.c[i] + pr.be[i])] + pr.d[i]);
        r.p[i] = pr.pmap[md(r.Ai[v] - pr.al[i])];
    }
}
static void score(const Prob &pr, Rep &r) {
    decrypt(pr, r);
    double q = 0; const int *p = r.p.data();
    for (int i = 0; i + 3 < pr.n; i++) q += Q[((p[i] * 26 + p[i + 1]) * 26 + p[i + 2]) * 26 + p[i + 3]];
    r.q = q; r.w = wordscore(p, pr.n); r.sc = q + lam * r.w;
}
static inline void setA(Rep &r, int x, int v) { int j = r.Ai[v]; int ox = r.A[x]; r.A[x] = v; r.A[j] = ox; r.Ai[v] = x; r.Ai[ox] = j; }
static inline void setB(Rep &r, int y, int v) { int j = -1; for (int k = 0; k < 26; k++) if (r.B[k] == v) { j = k; break; } swap(r.B[y], r.B[j]); }
int main(int argc, char **argv) {
    if (argc < 13) { fprintf(stderr, "usage\n"); return 1; }
    { FILE *f = fopen(argv[1], "rb"); Q.resize(456976); if (fread(Q.data(), 4, Q.size(), f) != Q.size()) return 2; fclose(f); }
    int minlen = atoi(argv[11]), maxlen = atoi(argv[12]);
    load_words(argv[2], minlen, maxlen);
    ifstream in(argv[3]); FILE *out = fopen(argv[4], "w");
    if (string(argv[5]) == "objcheck") {
        lam = atof(argv[9]);
        string ln;
        while (getline(in, ln)) {
            if (ln.empty()) continue;
            vector<string> f; { stringstream ss(ln); string t; while (getline(ss, t, '\t')) f.push_back(t); }
            auto csv = [](const string &s) { vector<int> v; stringstream q(s); string t; while (getline(q, t, ',')) v.push_back(stoi(t)); return v; };
            Prob pr; pr.n = f[1].size(); for (char ch : f[1]) pr.c.push_back(ch - 'A');
            pr.al = csv(f[2]); pr.be = csv(f[3]); pr.d = csv(f[4]);
            for (int k = 0; k < 26; k++) { pr.pmap[k] = f[5][k] - 'A'; pr.pinv[pr.pmap[k]] = k; }
            vector<int> a = csv(f[7]), b = csv(f[8]);
            Rep tr; for (int k = 0; k < 26; k++) { tr.A[k] = a[k]; tr.Ai[a[k]] = k; tr.B[k] = b[k]; }
            score(pr, tr); vector<int> tp = tr.p; double ts = tr.sc;
            int above = 0, above_bad = 0; double mx = -1e18; int mx_correct = -1;
            for (int side = 0; side < 2; side++) for (int x = 0; x < 26; x++) for (int y = x + 1; y < 26; y++) {
                Rep r = tr;
                if (side == 0) { int vx = r.A[x], vy = r.A[y]; r.A[x] = vy; r.A[y] = vx; r.Ai[vy] = x; r.Ai[vx] = y; } else swap(r.B[x], r.B[y]);
                score(pr, r); int corr = 0; for (int i = 0; i < pr.n; i++) corr += r.p[i] == tp[i];
                if (r.sc >= ts) { above++; if (corr < 95) above_bad++; }
                if (r.sc > mx) { mx = r.sc; mx_correct = corr; }
            }
            fprintf(out, "%s\t%.4f\t%d\t%d\t%.4f\t%d\n", f[0].c_str(), ts, above, above_bad, mx, mx_correct);
        }
        return 0;
    }
    int R = atoi(argv[5]); long SW = atol(argv[6]); double Tmin = atof(argv[7]), Tmax = atof(argv[8]); lam = atof(argv[9]);
    double pword = atof(argv[10]); pgibbs = argc > 13 ? atof(argv[13]) : 0; gtemp = argc > 14 ? atof(argv[14]) : 1; freeze = argc > 15 ? atoi(argv[15]) : 0; initmode = argc > 16 ? atoi(argv[16]) : 0;
    string line;
    while (getline(in, line)) {
        if (line.empty()) continue;
        vector<string> f; { stringstream ss(line); string t; while (getline(ss, t, '\t')) f.push_back(t); }
        Prob pr; pr.n = f[1].size();
        auto csv = [](const string &s) { vector<int> v; stringstream q(s); string t; while (getline(q, t, ',')) v.push_back(stoi(t)); return v; };
        for (char ch : f[1]) pr.c.push_back(ch - 'A');
        pr.al = csv(f[2]); pr.be = csv(f[3]); pr.d = csv(f[4]);
        for (int k = 0; k < 26; k++) { pr.pmap[k] = f[5][k] - 'A'; pr.pinv[pr.pmap[k]] = k; }
        mt19937_64 rng(stoull(f[6]));
        auto U = [&]() { return (double)(rng() >> 11) / 9007199254740992.0; };
        vector<double> T(R); for (int r = 0; r < R; r++) T[r] = Tmin * pow(Tmax / Tmin, (double)r / max(1, R - 1));
        vector<Rep> reps(R);
        for (auto &rp : reps) {
            vector<int> a(26), b(26); iota(a.begin(), a.end(), 0); iota(b.begin(), b.end(), 0);
            shuffle(a.begin(), a.end(), rng); shuffle(b.begin(), b.end(), rng);
            if ((freeze == 1 || initmode) && f.size() > 7) a = csv(f[7]);   // A given or initial
            if ((freeze == 2 || initmode) && f.size() > 8) b = csv(f[8]);   // B given or initial
            for (int k = 0; k < 26; k++) { rp.A[k] = a[k]; rp.Ai[a[k]] = k; rp.B[k] = b[k]; }
            score(pr, rp);
        }
        vector<int> lens; for (int L = minlen; L <= maxlen; L++) if (!bylen[L].empty()) lens.push_back(L);
        double best = -1e18; vector<int> bp; int bA[26], bB[26]; long acc_ex = 0, try_ex = 0, wtry = 0, wacc = 0;
        Rep save;
        for (long sw = 0; sw < SW; sw++) {
            for (int r = 0; r < R; r++) {
                Rep &rp = reps[r];
                for (int mv = 0; mv < 50; mv++) {
                    save = rp;
                    bool word = U() < pword, ok = true;
                    if (word) {
                        int L = lens[rng() % lens.size()];
                        if (L > pr.n) continue;
                        const auto &cw = cumw[L];
                        double x = U() * cw.back();
                        int wi = lower_bound(cw.begin(), cw.end(), x) - cw.begin();
                        const string &w = bylen[L][wi];
                        int t = rng() % (pr.n - L + 1);
                        bool viaA = freeze == 1 ? false : freeze == 2 ? true : (rng() & 1);
                        int xs[32], vs[32];
                        for (int j = 0; j < L && ok; j++) {
                            int i = t + j, P = pr.pinv[w[j] - 'A'];
                            int xa = md(P + pr.al[i]), yb = md(pr.c[i] + pr.be[i]);
                            if (viaA) { xs[j] = xa; vs[j] = md(rp.B[yb] + pr.d[i]); }
                            else { xs[j] = yb; vs[j] = md(rp.A[xa] - pr.d[i]); }
                            for (int k = 0; k < j; k++) if ((xs[k] == xs[j]) != (vs[k] == vs[j])) { ok = false; break; }
                        }
                        if (!ok) continue;
                        for (int j = 0; j < L; j++) { if (viaA) setA(rp, xs[j], vs[j]); else setB(rp, xs[j], vs[j]); }
                        wtry++;
                    } else if (U() < pgibbs) {
                        // Targeted letter move: choose position i and a letter by quadgram context, enforce via A or B.
                        int i = rng() % pr.n; double wts[26], tot = 0;
                        for (int L = 0; L < 26; L++) {
                            double s = 0; int save_l = rp.p[i]; rp.p[i] = L;
                            for (int st = max(0, i - 3); st <= min(i, pr.n - 4); st++) { const int *p = rp.p.data() + st; s += Q[((p[0] * 26 + p[1]) * 26 + p[2]) * 26 + p[3]]; }
                            rp.p[i] = save_l; wts[L] = exp(2.302585 * s / gtemp); tot += wts[L];
                        }
                        double x = U() * tot; int L = 0; while (L < 25 && (x -= wts[L]) > 0) L++;
                        int P = pr.pinv[L], xa = md(P + pr.al[i]), yb = md(pr.c[i] + pr.be[i]);
                        bool ga = freeze == 1 ? false : freeze == 2 ? true : (rng() & 1); if (ga) setA(rp, xa, md(rp.B[yb] + pr.d[i])); else setB(rp, yb, md(rp.A[xa] - pr.d[i]));
                    } else {
                        int a = rng() % 26, b = rng() % 26; if (a == b) continue;
                        bool sa = freeze == 1 ? false : freeze == 2 ? true : (rng() & 1); if (sa) { int va = rp.A[a], vb = rp.A[b]; rp.A[a] = vb; rp.A[b] = va; rp.Ai[vb] = a; rp.Ai[va] = b; }
                        else swap(rp.B[a], rp.B[b]);
                    }
                    double old = save.sc;
                    score(pr, rp);
                    double dlt = rp.sc - old;
                    if (dlt >= 0 || exp(dlt / T[r]) > U()) { if (word) wacc++; }
                    else rp = save;
                }
                if (rp.sc > best) { best = rp.sc; bp = rp.p; memcpy(bA, rp.A, sizeof bA); memcpy(bB, rp.B, sizeof bB); }
            }
            for (int r = 0; r + 1 < R; r++) {
                double dl = (reps[r + 1].sc - reps[r].sc) * (1 / T[r] - 1 / T[r + 1]);
                try_ex++;
                if (dl >= 0 || exp(dl) > U()) { swap(reps[r], reps[r + 1]); acc_ex++; }
            }
        }
        string bs(pr.n, '?'); for (int i = 0; i < pr.n; i++) bs[i] = 'A' + bp[i];
        double qb = 0; for (int i = 0; i + 3 < pr.n; i++) qb += Q[((bp[i] * 26 + bp[i + 1]) * 26 + bp[i + 2]) * 26 + bp[i + 3]];
        string sa, sb; for (int k = 0; k < 26; k++) { sa += (k ? "," : "") + to_string(bA[k]); sb += (k ? "," : "") + to_string(bB[k]); }
        fprintf(out, "%s\t%.4f\t%s\t%.3f\t%.2f\t%.2f\t%ld\t%ld\t%s\t%s\n", f[0].c_str(), best, bs.c_str(), (double)acc_ex / max(1L, try_ex), qb,
                wordscore(bp.data(), pr.n), wtry, wacc, sa.c_str(), sb.c_str());
        fflush(out);
    }
}
