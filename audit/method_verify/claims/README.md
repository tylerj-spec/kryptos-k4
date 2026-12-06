# Claim records (audit/method_verify/PROTOCOL.md section 1)

One file per publicly released method and key that is to be tested against K4, named `Cnnn.md`, committed before
the verifier runs. `verify_method.py --k4` refuses any claim record outside this directory, or one that is not
committed and unchanged.

Each record gives:
- **Source:** URL, author, date.
- **How the method was obtained:** an isolated fetch agent under the no-plaintext rule of `audit/K5_INTAKE.md` step 2,
  returning only the method and key description.
- **Exposure:** whether any claimed plaintext was present, and where (never its text).
- **Module:** where the module is kept (in the repository, or outside it if it is key-carrying), and exactly one line
  `Module sha256: <64 hex digits>`.
- **Result:** the verifier's summary, added after the run (counts, booleans, sha256 values and the verdict only).

No claim has been recorded yet.
