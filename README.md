# KerfPlan — Can this sheet fit both panels after the saw cut?

[Studio contract](https://explorer-studio-dev.genlayer.com/address/0x61471fd2fD66eD7D6f722F23e144249E945B8a7E) · [Finalized transactions](DEPLOYMENT.md) · [Recorded case](evidence/basic-demo.json)

A 65 × 45 printed panel and a 45 × 33 blank panel fit a 100 × 45 sheet exactly. The blank must turn, and the cut consumes the last two millimetres.

[Contract](KerfPlan.py) · [Example](example.json) · [Studio walkthrough](STUDIO-TEST.md) · [Final local state](evidence/local-demo.json)

## Who decides what

The owner locks a case-sensitive sheet serial, integer dimensions, an inter-piece gap and up to five job tickets. GenLayer validators independently map text to FREE, FIXED or UNCLEAR. First solve using only confirmed quarter turns. A second optimistic solve can explain which unresolved permissions would be needed. Only the first solution is eligible to consume stock.

## How to check the result

A dynamic program constructs slicing trees over all subsets. Each join stacks two rectangles on X or Y with one separating gap. Dominated footprints are discarded because neither join can benefit from a larger child. Among feasible footprints the minimum area wins, followed by width then height. Offsets give checkable coordinates. An owner-scoped serial can be committed to just one competing job.

**Sample outcome** — 65 mm + 2 mm + 33 mm = 100 mm. The blank turns 90 degrees and begins at x = 67.

1. A calls `submit_job(B, json(job))`. B checks the stock and instructions in `get_job(i)` and calls `inspect(i, job_hash)`.
2. Check `report.layout`. The first part spans 65 mm. A 2 mm gap puts the rotated 33 mm-wide blank at x = 67. The footprint ends at x = 100.
3. A calls `commit_sheet(i, plan_hash)`. Read `layout(i, plan_hash)` and compare its tree and coordinates with the inspected plan.

In these steps `json(field)` means JSON.stringify of that field in the example's inputs. The result ID comes from the opening call. Always read the current state with `get_job(i)`.

## Consensus boundary

The opening record binds chain, deployment, case number and the named accounts. The model receives only the relevant written evidence. A full prompt over 12,288 UTF-8 bytes is rejected before evaluation. Every validator evaluates that same input independently and compares a canonical receipt including every operational label, the evidence commitment, the prompt byte count and its digest. A different classification cannot pass simply because the final outcome happens to match. All calculations after that comparison use deterministic Python. The input is public. Use fictional or approved public material only.

## Reproduce the evidence

Use Python 3.12. The first two commands require only the standard library. They run the contract with simulated accounts and controlled classifications, compare every stage of the walkthrough and check the named test results against the saved reports.

```sh
python -B check_tests.py
python -B local_demo.py
```

512 three-piece stock and permission combinations compared with exhaustive rotation, order and cut choices. Includes a five-piece maximum case.

For the second check, install the pinned test packages in an isolated environment. [GenLayer Direct Mode](https://docs.genlayer.com/developers/intelligent-contracts/testing) uses the SDK named in the contract header. The first SDK setup can download a public runner bundle unless GENVM_PREBUILT_DIR points to an extracted copy. The recorded checks used the v0.6.0-rc20 release.

```sh
python -m pip install -r requirements-direct.txt
python -B direct_check.py
python -B interface_check.py
```

Direct Mode checks persisted state after each write, round-trips return values and replays the captured validator. The Windows adapter passes the SDK startup message over a pipe because Windows cannot unlink an open file. The model responses remain controlled. These reports make no claim about a live model, validator majority or finalized transaction.

- [Named unit results and source hashes](evidence/unit-tests.json)
- [Inputs, method arguments and saved state](evidence/local-demo.json)
- [Direct Mode checks](evidence/direct-mode.json)
- [SDK interface and verified views](evidence/interface.json)

## Boundary of the claim

This solves guillotine-style bounding layouts with spacing, not unrestricted nesting or machine control. It assumes no extra margin at the outside edges. A human must verify stock identity, tools, tolerances and the actual cut sequence. The serial lock is local to this contract and owner.
