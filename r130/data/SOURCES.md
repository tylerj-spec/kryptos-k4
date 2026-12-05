# R130 data: where the M-94 disk alphabets come from (retrieved 5 Dec 2026)

All web pages are untrusted data. Only the page hashes are kept here, not the pages themselves.

## The pinned set: `M94_DISKS.txt`
The file holds 25 rows, one per disk, in the form `NN L ALPHABET`:
- **NN** is the disk number, 1–25;
- **L** is the disk's identifying letter, B–Z (FM 24-5, 1939, para 51c);
- **ALPHABET** is the 26 rim letters in order, starting at A.

Disk R (17) reads ARMYOFTHEUS…, as Jerry Proc's page notes.

## Two independent transcriptions (`SOURCE_TABLES.json`)
| Source | Page sha256 | Agreement with the pinned set |
|---|---|---|
| Crypto Museum, M-94 page (www.cryptomuseum.com/crypto/usa/m94/index.htm) | 4f207a6b… | 648 of 650 letters. Disk 5, index 16, prints U (U appears twice and Y is missing). Disk 25, index 6, prints K (K appears twice and H is missing). Neither row is a permutation |
| Jerry Proc, M-94 page (www.jproc.ca/crypto/m94.html), "wheel identification matrix provided courtesy of George Mace" | d69e6bc6… | 650 of 650 letters |

How the two tables are related is not known. The Crypto Museum's errors are absent from Jerry Proc's table, so the
Crypto Museum did not copy that table as it now stands.

## Primary-source check (`FM_EXAMPLES.json`)
Two US Army manuals print a worked M-94 encipherment with the key phrase CHINESE LAUNDRY:
- **Basic Field Manual Vol. IV, Signal Communication (1931)**, Chapter 6, Section III, paras 210–211: 111 letters in 5
  lines. OCR text sha256 8cbebd36….
- **FM 24-5, Signal Communication (1939)**, Chapter 2, Section VI, paras 53–54: 91 letters in 4 lines. OCR text sha256
  ef6c62f1….
  - The 1942 edition, paras 58–59, prints the same example and ciphertext.

**What the check shows:**
- The numerical key that the manuals' procedure gives (3 10 12 16 6 21 7 14 1 23 17 5 20 25 4 11 13 18 8 22 9 15 2 24
  19) equals the key printed in both manuals.
- With the pinned set, all **202 of 202** letter pairs fit, with one row offset per line:
  - 1931: 12, 19, 24, 7, 16;
  - 1939: 20, 10, 9, 4.
- **With the Crypto Museum table as printed, exactly 3 pairs fail, all in the 1931 example:**
  - line 3, slot 14 (disk 25): F→H;
  - line 4, slot 12 (disk 5): I→Y;
  - line 4, slot 14 (disk 25): I→H.

  At their lines' offsets, these three pairs put Y at index 16 of disk 5 and H at index 6 of disk 25. Those are the two
  corrections, and they are what Jerry Proc's table prints.
- **The 1939 example also confirms the U at index 4 of disk 5** (its line 4 maps A→U at offset 4). So the duplicated U
  that is wrong is the one at index 16.

**Coverage.** The examples touch 9–16 letters of each disk. They pin only those letters' relative positions, so they
are a strong spot check, not a full third transcription.

## One OCR correction
The 1931 manual prints its cipher message twice. In the first copy, the OCR gives the third group of line 1 as QBFY5;
the second copy reads Q B F Y N. QBFYN is used, and it fits under the pinned set.

## Not sourced
- **The Bazeries 1891 cylinder (20 disks of 25 letters).** Its alphabets were not found on the allowed hosts. It is
  outside R130.
- **Navy CSP-488.** Jerry Proc's page calls it the Navy version of the M-94. That its disks are identical was not
  separately verified.
