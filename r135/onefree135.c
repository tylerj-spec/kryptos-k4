/* R135 primary kernel: in-place running key from a corpus with ONE FREE ALPHABET, exact.
 * Derived from r40/audit/onefree.c (the T6-replayed kernel for R40/R42); the definitions are unchanged:
 *
 * Mode PA: cipher alphabet CA fixed (7 choices), plaintext alphabet FREE.
 *   value y_j = CA^-1(c_j) - k_j  (op 0, "VIG|BEAU")   or   CA^-1(c_j) + k_j  (op 1, "VARB")   (mod 26)
 *   Some plaintext alphabet fits iff the relation  plaintext letter p_j <-> y_j  is a partial bijection.
 * Mode CA: plaintext alphabet PA fixed (7), cipher alphabet FREE.
 *   value z_j = PA^-1(p_j) + k_j  (op 0, "VIG")   or   PA^-1(p_j) - k_j  (op 1, "BEAU|VARB")
 *   Some cipher alphabet fits iff  ciphertext letter c_j <-> z_j  is a partial bijection.
 * V  = number of checked-position pairs violating the bijection: (same value, different letter) + (same letter,
 *      different value). V = 0 <=> consistent (EXACT).
 * V1 = min over checked positions j of the violating pairs not involving j. V1 = 0 <=> the other positions are
 *      consistent (one wrong published letter, one mis-carved ciphertext letter, or one key-text difference: DROP).
 * Naming: R135 names a mode by its FREE alphabet; R40's onefree.c labels its output by the FIXED one. R135 mode PA
 * (free plaintext alphabet) is R40's mode 0 ("CA=" in its labels); R135 mode CA is R40's mode 1. Same equations.
 * New here: keys are read from every document of a corpus file, forward or reversed, numbered AZ or KRY, at every
 * offset with the 97-letter window inside the document; V1; hit lists. Every 997th test is re-counted by brute force
 * over all pairs (V and V1) and any mismatch aborts (exit 2).
 *
 * Usage: onefree135 PA|CA CT97 LETTERS97('?' = unchecked) CORPUS.bin OUT.tsv [PART NPARTS]
 *   Only documents d with d % NPARTS == PART are scanned (default 0 1: all); document indices stay global.
 * CORPUS.bin: "R135CORP" | int64 ndocs | int64 len[ndocs] | the letters A-Z of every document, concatenated.
 * Output (tab separated): hit lines "hit KIND doc dir numbering alphabet op offset V V1 drops", minimum lines, totals,
 * and the V and V1 histograms. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define N 97
#define NA 7
#define MAXHITS 100000
#define MAXMIN 1000
static const char *ALNAME[NA] = {"AZ", "KRY", "PALP", "ABSP", "ACAKRY", "ACAPAL", "ACAABS"};
static const char *ALPH[NA] = {"ABCDEFGHIJKLMNOPQRSTUVWXYZ", "KRYPTOSABCDEFGHIJLMNQUVWXZ", "PALIMSETBCDFGHJKNOQRUVWXYZ",
                               "ABSCIDEFGHJKLMNOPQRTUVWXYZ", "KAHUOFNPDLXRBIVSGQTEMZYCJW", "ACOZEJWIFRLDQMGUPBNYSHVTKX",
                               "ADJOUZBEKPVCGMRXIHNTYSFLQW"};
static int inv[NA][26];
static int npos, pos[N], lab[N], base_val[NA][N], mode, cl[26];
static long long sl, hist[N * N], hist1[N * N], total, nexact, ndrop, minV = 1LL << 60, minV1 = 1LL << 60;
static long long nminV, nminV1, nself;
static int cv[26], cb[26 * 26];
static FILE *outf;
static char hitbuf[96];

static int MOD26[52];

static void die(const char *m) { fprintf(stderr, "%s\n", m); exit(1); }

/* brute force: V and V1 straight from the definition */
static void brute(const int *val, long long *V, long long *V1) {
    long long v = 0, inv_[N] = {0};
    for (int x = 0; x < npos; x++) for (int y = x + 1; y < npos; y++)
        if ((val[x] == val[y]) != (lab[x] == lab[y])) { v++; inv_[x]++; inv_[y]++; }
    long long best = v;
    for (int j = 0; j < npos; j++) if (v - inv_[j] < best) best = v - inv_[j];
    *V = v; *V1 = best;
}

static void test(const int *key, int doc, int dir, int num, long off) {
    for (int a = 0; a < NA; a++) for (int op = 0; op < 2; op++) {
        int val[N];
        long long sv = 0, sb = 0;
        for (int j = 0; j < npos; j++) {
            /* sign: mode PA op 0 and mode CA op 1 subtract the key; the others add it */
            int v = MOD26[base_val[a][j] + ((mode == 0) == (op == 0) ? 26 - key[j] : key[j])];
            val[j] = v;
            sv += cv[v]++;
            sb += cb[lab[j] * 26 + v]++;
        }
        long long V = sv + sl - 2 * sb, V1 = 0;
        int drops[N], nd = 0;
        if (V > 0) {
            long long mx = 0;
            for (int j = 0; j < npos; j++) {
                long long ij = (cv[val[j]] - 1) + (cl[lab[j]] - 1) - 2LL * (cb[lab[j] * 26 + val[j]] - 1);
                if (ij > mx) mx = ij;
            }
            V1 = V - mx;
            if (V1 == 0)
                for (int j = 0; j < npos; j++) {
                    long long ij = (cv[val[j]] - 1) + (cl[lab[j]] - 1) - 2LL * (cb[lab[j] * 26 + val[j]] - 1);
                    if (ij == V) drops[nd++] = j;
                }
        }
        for (int j = 0; j < npos; j++) { cv[val[j]] = 0; cb[lab[j] * 26 + val[j]] = 0; }
        if (total % 997 == 0) {
            long long bV, bV1;
            brute(val, &bV, &bV1);
            if (bV != V || bV1 != V1) { fprintf(stderr, "SELFCHECK FAIL %lld %lld %lld %lld\n", V, bV, V1, bV1); exit(2); }
            nself++;
        }
        total++;
        hist[V]++; hist1[V1]++;
        int needV = V <= minV, needV1 = V1 <= minV1, hit = V == 0 || V1 == 0;
        if (!(needV || needV1 || hit)) continue;
        const char *opn = mode == 0 ? (op == 0 ? "VIG|BEAU" : "VARB") : (op == 0 ? "VIG" : "BEAU|VARB");
        snprintf(hitbuf, sizeof hitbuf, "%d\t%s\t%s\t%s\t%s\t%ld", doc, dir ? "rev" : "fwd", num ? "KRY" : "AZ",
                 ALNAME[a], opn, off);
        if (hit) {
            if (V == 0) nexact++; else ndrop++;
            if (nexact + ndrop <= MAXHITS) {
                fprintf(outf, "hit\t%s\t%s\t%lld\t%lld\t", V == 0 ? "EXACT" : "DROP", hitbuf, V, V1);
                for (int d = 0; d < nd; d++) fprintf(outf, d ? ",%d" : "%d", drops[d]);
                fprintf(outf, "\n");
            }
        }
        if (V < minV) { minV = V; nminV = 0; }
        if (V == minV && nminV++ < MAXMIN) fprintf(outf, "minV\t%lld\t%s\n", V, hitbuf);
        if (V1 < minV1) { minV1 = V1; nminV1 = 0; }
        if (V1 == minV1 && nminV1++ < MAXMIN) fprintf(outf, "minV1\t%lld\t%s\n", V1, hitbuf);
    }
}

int main(int argc, char **argv) {
    if (argc != 6 && argc != 8) die("usage: onefree135 PA|CA CT97 LETTERS97 CORPUS.bin OUT.tsv [PART NPARTS]");
    long part = 0, nparts = 1;
    if (argc == 8) {
        char *e1, *e2;
        part = strtol(argv[6], &e1, 10);
        nparts = strtol(argv[7], &e2, 10);
        if (*e1 || *e2 || nparts < 1 || part < 0 || part >= nparts) die("bad PART NPARTS");
    }
    for (int i = 0; i < 52; i++) MOD26[i] = i % 26;
    if (strcmp(argv[1], "PA") && strcmp(argv[1], "CA")) die("mode must be PA or CA");
    mode = strcmp(argv[1], "CA") == 0;
    const char *ct = argv[2], *want = argv[3];
    if (strlen(ct) != N || strlen(want) != N) die("need 97 letters");
    for (int a = 0; a < NA; a++) {
        for (int i = 0; i < 26; i++) inv[a][i] = -1;
        for (int i = 0; i < 26; i++) inv[a][ALPH[a][i] - 'A'] = i;
        for (int i = 0; i < 26; i++) if (inv[a][i] < 0) die("alphabet is not a permutation");
    }
    npos = 0;
    for (int i = 0; i < N; i++) {
        if (ct[i] < 'A' || ct[i] > 'Z') die("ciphertext must be A-Z");
        if (want[i] == '?') continue;
        if (want[i] < 'A' || want[i] > 'Z') die("letters must be A-Z or ?");
        pos[npos] = i;
        lab[npos] = mode == 0 ? want[i] - 'A' : ct[i] - 'A';
        for (int a = 0; a < NA; a++) base_val[a][npos] = mode == 0 ? inv[a][ct[i] - 'A'] : inv[a][want[i] - 'A'];
        npos++;
    }
    for (int j = 0; j < npos; j++) sl += cl[lab[j]]++;
    /* corpus */
    FILE *f = fopen(argv[4], "rb");
    if (!f) die("cannot open corpus");
    char magic[8];
    int64_t nd;
    if (fread(magic, 1, 8, f) != 8 || memcmp(magic, "R135CORP", 8) || fread(&nd, 8, 1, f) != 1 || nd <= 0)
        die("bad corpus header");
    int64_t *lens = malloc(nd * sizeof(int64_t));
    if (fread(lens, 8, nd, f) != (size_t)nd) die("bad corpus lengths");
    int64_t L = 0, maxlen = 0;
    for (int64_t d = 0; d < nd; d++) { if (lens[d] < 0) die("bad length"); L += lens[d]; if (lens[d] > maxlen) maxlen = lens[d]; }
    char *text = malloc(L);
    if (fread(text, 1, L, f) != (size_t)L) die("short corpus");
    if (fgetc(f) != EOF) die("trailing bytes in corpus");
    fclose(f);
    for (int64_t i = 0; i < L; i++) if (text[i] < 'A' || text[i] > 'Z') die("corpus must be A-Z");
    outf = fopen(argv[5], "w");
    if (!outf) die("cannot open output");
    int *kc = malloc(maxlen * sizeof(int));
    int key[N];
    int64_t start = 0, ndone = 0, lettersdone = 0;
    for (int64_t d = 0; d < nd; d++) {
        int64_t len = lens[d];
        if (d % nparts != part) { start += len; continue; }
        ndone++; lettersdone += len;
        for (int dir = 0; dir < 2; dir++) for (int num = 0; num < 2; num++) {
            for (int64_t i = 0; i < len; i++) {
                char ch = dir ? text[start + len - 1 - i] : text[start + i];
                kc[i] = inv[num][ch - 'A'];
            }
            for (int64_t off = 0; off + N <= len; off++) {
                for (int j = 0; j < npos; j++) key[j] = kc[off + pos[j]];
                test(key, (int)d, dir, num, (long)off);
            }
        }
        start += len;
    }
    fprintf(outf, "corpus_docs\t%lld\ncorpus_letters\t%lld\npart\t%ld\nnparts\t%ld\ndocs_scanned\t%lld\n"
            "letters_scanned\t%lld\nchecked_positions\t%d\n", (long long)nd, (long long)L, part, nparts,
            (long long)ndone, (long long)lettersdone, npos);
    fprintf(outf, "settings\t%lld\nexact\t%lld\ndrop\t%lld\nmin_V\t%lld\nn_min_V\t%lld\nmin_V1\t%lld\nn_min_V1\t%lld\n"
            "selfchecks\t%lld\nhits_truncated\t%d\n", total, nexact, ndrop, minV, nminV, minV1, nminV1, nself,
            nexact + ndrop > MAXHITS);
    for (int v = 0; v < N * N; v++) if (hist[v]) fprintf(outf, "V\t%d\t%lld\n", v, hist[v]);
    for (int v = 0; v < N * N; v++) if (hist1[v]) fprintf(outf, "V1\t%d\t%lld\n", v, hist1[v]);
    fclose(outf);
    return 0;
}
