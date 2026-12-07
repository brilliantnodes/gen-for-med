# Development runs (not the record)

Before the final version, the contract went through v1, v2, v2.1 and v2.2 on GenLayer Studio. Those runs used many
throwaway contracts (listed in `contracts.json`, with the run file each comes from under `examples/`). The earlier
site merged them off-chain; the independent audit of 7 Dec 2026 (finding C1) showed that this meant there was no single
record. Their data are kept here only for the record:

- `verdicts.json`, `verdicts.csv`: the merged v2.1/v2.2 data as published at commit cd93cc9;
- `verdicts-v21.json`: the v2.1 data before the v2.2 re-run;
- `accuracy.json`, `ACCURACY-v2.1.md`, `ACCURACY-v2.2.md`: development-set results (the set the rules were tuned on);
- `dashboard.json`, `unclear*.json`, `run-summary.json`: the old dashboard data.

Nothing here is used on the site, by the CLI or in any headline number. The record is the one canonical contract in
`docs/data/contract.json` (contract v2.3).
