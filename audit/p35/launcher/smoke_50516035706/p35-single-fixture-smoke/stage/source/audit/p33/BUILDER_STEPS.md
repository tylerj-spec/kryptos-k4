# P33 acceptance build: steps for the builder (Tyler), Option L

Run these on a computer this Claude Code session cannot reach. Nothing here needs Claude Code, and nothing secret
is ever typed into a chat, an issue, a pull request or a CI log. Python 3.10 or newer; standard library only.
Steps A and C below are the builder's two commits in `PREREGISTRATION.md` §7.

## Before you start
1. The freeze (step F) and the rehearsal (step R) are merged on `main`, and the rehearsal's reveal check passed in CI.
2. Get the frozen code and check it has not moved:
   ```
   git clone https://github.com/tylerj-spec/kryptos-k4.git && cd kryptos-k4     # or: git pull on main
   sha256sum -c audit/p33/PROTOCOL.sha256        # every line must say OK (macOS: shasum -a 256 -c ...)
   ```
   If any line fails, stop and say so; do not build.

## Step A: seed, pool, build, one commit
3. Make the seed and keep it only in a file outside the repository:
   ```
   python3 -c "import secrets; print(secrets.token_hex(32))" > ~/p33_seed.txt
   chmod 600 ~/p33_seed.txt
   ```
4. Fetch the fresh pool (about 40 books from Project Gutenberg, a few minutes; it prints counts only):
   ```
   python3 -I audit/p33/fetch_pool.py --seed-file ~/p33_seed.txt --out ~/p33_pool
   ```
5. Build with the frozen counts (prints counts and hashes only):
   ```
   python3 -I audit/p33/builder.py --seed-file ~/p33_seed.txt --pool ~/p33_pool --out audit/p33/acceptance/a1 \
     --counts D1=40,D2=40,D3=40,D4=40,O3=40,N1=50,N2=50,N3=50,O1=50,O2=50
   ```
6. The directory must hold exactly two files, `challenges.json` and `truth.sealed`. Commit both in **one** commit
   and get it onto `main` (push, or a pull request merged with a merge commit):
   ```
   ls audit/p33/acceptance/a1          # challenges.json  truth.sealed
   git add audit/p33/acceptance/a1/challenges.json audit/p33/acceptance/a1/truth.sealed
   git commit -m "P33 acceptance build a1 (sealed)"
   ```
   Both files are safe to publish: the truth is encrypted under the seed, and `challenges.json` carries only
   ciphertexts and commitments.
7. Tell Claude Code that build `a1` is on `main`. Keep `~/p33_seed.txt` and `~/p33_pool` private and unchanged.

## Step B (Claude Code)
Claude Code runs the frozen solver on `challenges.json` and merges `answers.json` and `solver_log.txt` in one commit.

## Step C: reveal, after the answers are on `main`
8. Update to the `main` that holds the answers (the reveal commit must come after them in history), check that the
   answers are there, and only then reveal:
   ```
   git checkout main && git pull
   ls audit/p33/acceptance/a1          # answers.json  challenges.json  solver_log.txt  truth.sealed
   cp ~/p33_seed.txt audit/p33/acceptance/a1/SEED_REVEAL.txt
   git add audit/p33/acceptance/a1/SEED_REVEAL.txt
   git commit -m "P33 acceptance a1: seed reveal"
   ```
   and get that single commit onto `main`.
9. The `p33-reveal` workflow then checks the order and the freeze, opens the truth and scores it. Its result is in
   the workflow log and in the `p33-evaluations` artifact. Anyone can repeat it:
   ```
   python3 -I audit/p33/reveal_check.py audit/p33/acceptance/a1 --out evaluation.json
   ```

## If something goes wrong
- `fetch_pool.py` or `builder.py` fails: nothing is committed; say what was printed (it never prints the seed or a
  book number). A sealed build hides its error details on purpose; rerunning after a fix is fine before step 6.
- Anything was committed out of order, or a file had to be committed twice: do not try to repair history. Say so;
  the set is reported as void and a new label (`a2`) with a new seed is used.
