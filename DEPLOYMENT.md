# KerfPlan on Studio Devnet

[Open the verified deployment](https://explorer-studio-dev.genlayer.com/address/0x61471fd2fD66eD7D6f722F23e144249E945B8a7E) · chain 61997 · case 0

The committed sheet fits exactly. The first panel uses 65 mm, a 2 mm gap follows and the rotated blank starts at 67 mm and ends at 100 mm.

The deployment and all 3 calls finalized with majority agreement. Each transaction carried zero value. Only devnet fees applied. Each participant is a separate synthetic test account.

| Account role | Transaction | Status | Initial validators |
| --- | --- | --- | ---: |
| owner | [deployment](https://explorer-studio-dev.genlayer.com/tx/0xea0d27c4293a1fb968c53196a4e5c5ddc3beeae85323b50b3e798c1636d6bc80) | FINALIZED | 5 |
| owner | [step-1-submit_job](https://explorer-studio-dev.genlayer.com/tx/0x946f3cef71abf1a9532254a547f9204bde4210e14ef36fd872ee4e1cdeb0373a) | FINALIZED | 5 |
| peer | [step-2-inspect](https://explorer-studio-dev.genlayer.com/tx/0x3c84e61f9d76ffb01883858e267379da3b321db1854696e72be8bb53d495a910) | FINALIZED | 5 |
| owner | [step-3-commit_sheet](https://explorer-studio-dev.genlayer.com/tx/0x98f5c2a3e5b3f4f3fb637992f3f82cfaf0d0b096ab876ae5495bb884bae360cd) | FINALIZED | 5 |

## Inspect this case

Read `get_job(0)` and compare the response with `finalState` in the [recorded demo](evidence/basic-demo.json). The checks array records the additional view calls, arguments and returned values.

The source bytes and SDK schema were compared with the Studio deployment. Run `python -B verify_studio.py` to recompute each transition locally from the recorded verdict. The transaction links above provide the independent network records.

Source SHA-256 `978121c8e4cedea2aaafa92e004dcb2d19ae6bfa3c87b63fa354bf1b6042ce91`

[Walkthrough](STUDIO-TEST.md) · [Contract source](KerfPlan.py)
