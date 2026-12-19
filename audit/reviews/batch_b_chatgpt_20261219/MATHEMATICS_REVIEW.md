# R102-R105 substantive mathematical review, 19 December 2026

Affected ledger IDs: L191-L194 (reviewed claims only; no ledger promotion in this note).
Validation: independent derivations and the finite synthetic checks in `MATH_RESULT.json`; explicit complete
nonuniqueness witnesses in `NONUNIQUENESS_WITNESSES.json`. No K4 input. Supplemental S105 recovery panel is a separate
registered experiment; its answers and truth must follow their own freeze order.
Independent review: ChatGPT reviewing Claude's implementation. ChatGPT agents are one reviewer.

## Assessment

The inspected R102 equation builder and CRT argument, and the R105 reduction, gauge, reflection and histogram
calculation, are mathematically sound within their stated model. The independent checks below found no disagreement.
This is stronger than recounting a results file, but it is not a complete batch-B closeout or a new K4 result.

The strongest scientific correction concerns R103's prose: zero fits among unrelated sampled passages does not prove
that a ciphertext has a unique English plaintext. For F=A there are explicit, coherent English counterexamples,
including two different 97-letter texts with complete keys that produce identical ciphertexts at every position.
The registered zero-of-3000 count and R105's near-recovery capability are separate claims and are not refuted by this.

## 1. R102: exactness and scope

For every known direct pair, the defining equation is

    b(C_i) - s1*a(P_i) - s2*f(P_(i-L)) - c = 0 mod 26.

`rows` encodes this equation with separate rank variables for A and B and a constant column for straight-alphabet
feedback. Repeated letters must combine coefficients; cancellation and coefficients +2 or -2 are legitimate.
Independent numeric evaluation of 2,790 equations across all three feedback modes, four sign pairs and lags
1, 2, 5, 13 agreed with the specification, including partially known hypotheses.

The CRT criterion is necessary and sufficient for the tested finite linear system with injective visible ranks:

1. Every mod-26 solution maps to affine solutions mod 13 and mod 2.
2. Inside either alphabet, a residue mod 13 has only two possible lifts to mod 26. More than two letters sharing
   that residue is impossible.
3. If exactly two visible letters share a residue, their mod-2 values must differ. The GF(2) separation equations
   impose precisely those inequalities. Letters with unequal mod-13 residues cannot collide mod 26.
4. CRT therefore yields distinct mod-26 visible ranks in each alphabet. Assign unused ranks to unused letters to
   complete both permutations. The two alphabets have separate injectivity requirements.

The independent binary-letter oracle exhaustively considered 625 pairs of nonzero ranks for the visible letter `B`,
using translation symmetry to fix the visible letter `A` to rank zero in each of the two independent alphabets.
It agreed on all 60 tested closed instances (1 consistent,
59 inconsistent). The consistent witness was independently forward-encrypted, including the freely selected primer.
These small-alphabet cases do not replace the proof or cover all large systems; the separate affine-space check
also compared 32 systems against all 11,980 vectors in their finite domains.

For a closed partial hypothesis, every constrained non-primer position has its required predecessor fixed. The
equations are therefore sufficient for that hypothesis: a free additive primer supplies the first position of each
chain, and unconstrained tails can be extended recursively. For scattered, non-closed hypotheses, the direct-pair
equations remain only necessary. Passing them is not proof of a full-chain plaintext completion. This is consistent
with the later R109 scope correction.

### Minor documentation finding

The `dfs102.py` header says every coefficient is a unit modulo 26. This is false when equal letters combine to +2
or -2; the independent row checks encountered 244 such coefficients. The executable DFS is cautious: it propagates a
single unknown only when the coefficient belongs to its inverse table, and otherwise branches. No implementation
failure is established by this header mistake. Correct it through an additive note or a future version, not by
changing frozen source.

## 2. R103: what its null experiment establishes

The recorded experiment tested unrelated Carter passages at the true lag against the twelve sign/feedback
conventions. It found no fits in 3,000 trials. The unknown-lag exploration was not run. This estimates a property of
that registered sampler; it is not an exhaustive test of English, an adversarial alternative-plaintext search or a
uniqueness proof. Any nominal binomial upper bound must be understood in that sampling context, with ten trials
sharing each of 300 ciphertexts, rather than presented as a universal false-solution guarantee.

There is a structural reason to avoid the unrestricted uniqueness wording. For F=A, let pi be any permutation of
letter names. Replace P by pi(P) and the alphabet A by pi(A), leaving B, signs, lag, constant and additive primer
unchanged. Then

    (pi(A))^-1(pi(P_i)) = A^-1(P_i)

at every position. The entire ciphertext is unchanged, including the primer positions. The language model must
distinguish these relabellings; the cipher equations do not.

An explicit pair is:

> HE SAT BESIDE AN OLD OAK AND READ A BRIEF NOTE AS RAIN DRIPPED FROM ITS LEAVES INTO A DAMP GRASSY LANE BESIDE A SMALL POND

and the same sentence beginning **WE SAT**. Each has 97 A-Z letters. The first has one H and no W, so exchanging H
and W changes exactly one plaintext position. Both are coherent English. `check_nonuniqueness.py` supplies twelve
complete pairs of keys covering all four signs and lags 1, 3, 5; every pair encrypts to the same 97-letter ciphertext
and each inverse gives its own full plaintext.

This refutes the unrestricted sentence "the ciphertext determines the English plaintext" in the original R103
result note. It does not refute its observed zero-of-3000 result, nor does it negate a metric allowing seven incorrect
letters. Keep the frozen IDENTIFIABLE label as historical registration terminology; add a scope correction describing
it as low false consistency under the sampled unrelated-passage null. Do not infer any K4 exclusion from this example.

## 3. R104/R105: reduction, gauge and full witnesses

With B supplied and F=A, put y_i=B^-1(C_i), x_i=A^-1(P_i). Since s1 is its own inverse,

    x_i = s1*(y_i-c) + sigma*x_(i-L), sigma=-s1*s2.

For fixed c and zero starts, changing chain start r by o_r changes position i=r+tL by sigma^t*o_r. The source's
`chain_ranks` and `apply_offsets` are exactly this recurrence and homogeneous solution.

Let h be the first chain's starting rank and x'_i=x_i-h. A translated plaintext alphabet A'[v]=A[v+h] gives the same
plaintext. Substitution into the original equation gives

    c' = c + (s1+s2)*h mod 26.

When sigma=+1 the signs are opposite and c'=c. When sigma=-1 they are equal and c'=c+2*s1*h. This establishes the
registered gauge and the 26^L grid over c' and L-1 remaining starts. The gauge says nothing about the correctness of
the later heuristic pruning or the English scorer.

For simultaneous sign reflection, A'[v]=A[-v] has ranks -x_i. Negating both signs therefore preserves the recurrence.
The additive primer can remain unchanged. The independent cross-product checks exercised all four signs, lags 1-8
and 96, with two synthetic plants in each cell: 72 plants and 6,984 positions, zero failures. The legacy G1 loop
coupled lag and sign by the same index; this check expands the combination coverage.

### Primer omission is a recording limitation, not an impossible completion

The original G3 checked positions L through 96. Under this model's free additive primer, any retained plaintext and
alphabet that pass those tail equations have a unique completing primer at the first L positions:

    k_i = B^-1(C_i) - s1*A^-1(P_i) mod 26, i<L.

Thus the tail check was logically enough to establish existence of a full key under the free-primer model. It did
not retain the explicit full witness that current procedure requires. The supplemental panel saves the primer and
all key material and independently verifies both full encryption and recursive decryption. Re-encryption validates
consistency, not whether an output is the historical plaintext.

## 4. R105: exact stage 1 and heuristic remaining stages

Partition each rank chain into subchains with constant offset sign. For subchain histograms h_j and shifts d_j,
the pooled sum of squares equals

    sum_j ||h_j||^2 + 2*sum_(j<k) sum_u h_j(u)*h_k(u+d_j-d_k).

That is the source's circular cross-correlation table, including same-chain even/odd interactions for sigma=-1.
All intermediate values are small integers (the final count is at most 97 squared), so binary64 represents them
exactly here. Independent direct histograms agreed at 5,442 grid points across thirty tables, with exhaustive
offsets for lags 1-3 and fixed sampled offsets for lags 4-5, lengths 13, 26 and 97.

The solver's remaining selection is heuristic: retain 4,000 grids by histogram, 200 after a substitution-invariant
ngram score, ten after quick annealing, then select one full-anneal result. Failure is never a cipher exclusion.
The optional truth trace in `solve` is consulted only after the winning output has been selected and consumes no
randomness; source inspection found no path by which it changes scoring, pruning or the returned candidate.

The historical near-recovery endpoint is at least 90 of 97 letters, not exact decryption. The frozen result reports
42/50 near-recoveries and 17/50 exact, with several wrong texts scoring above all tested decoys. The supplemental
panel retains this distinction and does not alter the model or its gates.

## 5. Provenance and remaining work

The inspected R105 solver SHA256 is `ba31ac473b072280c198b326690fb242591aed25681a673f676dad77a13368c0`; the inherited
quadgram bytes match `d2a64e70154725a0c0d1901690df47c73086e0bfc112ad419aad2eb069f89a43`; and the Carter corpus bytes
match `0e408f298b4d0953b7f797dc098c1109ca8f7ace7ddeb5503969b48bd1aa7401`. Matching bytes do not establish the
quadgram training corpus's provenance. Git history records registration 4576cb0, source 310c4de and result freeze
f4b8b88 in that order. This review did not independently prove the separate remote push events.

At this note's preparation, the new 80-case panel was running and no answer accuracy had been examined. No panel
outcome is asserted here. A later result note must identify its registration, answer freeze and separate truth reveal,
report every original bar and complete witness, and give a specific disposition of R106's dependency. The R114
floating-point boundary and incomplete retained-witness coverage remain historical issues requiring explicit
disposition; this review does not silently relabel that frozen run VALIDATED.
