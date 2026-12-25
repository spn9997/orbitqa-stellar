# OrbitQA — verifiable QA test-run receipts on Stellar

Freelance QA has a trust problem: a client pays for a test run, but the report can be
edited afterwards, and a tester can be accused of never running it. OrbitQA binds the
payment to the report. The client pays the tester in XLM with the **SHA-256 hash of the
canonical test report as the Stellar HashMemo**. Anyone can later fetch the transaction
from Horizon and check that the on-chain memo matches the report file they were given —
if one test result was flipped after payment, the hash will not match.

Built for **Stellar Hacks: Full Orbit** (DoraHacks, deadline 29 Dec 2026 20:00 UTC).
Testnet demo; no real funds, ephemeral keys generated in memory and never saved.

## Live testnet proof (25 Dec 2026)
- Payment tx: `b4b96e6b412bbcf9ffbadc3d9f128d6e66e61d6ea769f3adb67f7f62c6de9bf2`
- Explorer: https://stellar.expert/explorer/testnet/tx/b4b96e6b412bbcf9ffbadc3d9f128d6e66e61d6ea769f3adb67f7f62c6de9bf2
- Report SHA-256: `1b1ee2052ecc1e7b7a674405c454652e8679c5343af8cebd1e75f60cb5962ecb`
- `verify` output: `MATCH: true` (see `verify-proof.txt`)

## Run it (2 minutes)
```bash
pip install -r requirements.txt
python -m orbitqa.cli demo   --report examples/test-report.json   # funds 2 testnet accounts, pays 1 XLM + report-hash memo
python -m orbitqa.cli verify --tx <TX_HASH_FROM_DEMO> --report examples/test-report.json
python -m pytest -q   # 3 tests, no network
```
Try tampering: change one `"pass"` to `"fail"` in the report and re-run `verify` — MATCH becomes false.

## How it works
1. Report JSON is canonicalised (sorted keys, compact separators) so formatting never breaks verification.
2. SHA-256 of the canonical bytes = exactly 32 bytes = a Stellar HashMemo.
3. Client → tester payment carries that memo; Horizon is the public receipt book.
4. `verify` fetches the tx, base64-decodes the memo, compares to the local report hash.

## Who it's for / next steps
Solo QA testers and small agencies selling test runs; next: mainnet + USDC asset,
multi-sig release on PASS verdict, web UI. MIT licensed.
AI disclosure: code written with AI assistance (Muse), reviewed and test-run by the entrant.
