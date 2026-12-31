# KerfPlan | Studio walkthrough

Deploy [the exact standalone source](KerfPlan.py) with an empty constructor on Studio Devnet. Use two distinct test accounts A and B, with zero value on every call and test network fees only. Wait for finality after each write. Use the actual ID returned by the opening write for i. The local fixture uses case 0.

Open [example.json](example.json). Let `json(field)` mean `JSON.stringify(example.inputs[field])`. Only inputs, account addresses, the case number and actual readback values belong in the calls. The labels and expected outputs are solely for checking the result. Do not send them to the contract.

1. A calls `submit_job(B, json(job))`. B checks the stock and instructions in `get_job(i)` and calls `inspect(i, job_hash)`.
2. Check `report.layout`. The first part spans 65 mm. A 2 mm gap puts the rotated 33 mm-wide blank at x = 67. The footprint ends at x = 100.
3. A calls `commit_sheet(i, plan_hash)`. Read `layout(i, plan_hash)` and compare its tree and coordinates with the inspected plan.

## Record the observed result

Use the orientation ballot, cut tree, exact panel positions and final sheet commitment. Save the deployed source comparison, chain ID, Explorer contract URL, finalized transaction hashes and the final `get_job(i)` response. If the real model produces a different receipt, preserve it and report the difference. A synthetic local report is never a substitute for a transaction.

Expected local outcome — 65 mm + 2 mm + 33 mm = 100 mm. The blank turns 90 degrees and begins at x = 67.
