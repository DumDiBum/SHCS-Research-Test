# SHCS Research Test

**SHCS-PUBLIC-HELLO-2026**

Public connectivity sandbox. Every value in this repository is synthetic. This repository is independent of the productive SHCS and does not contain actual securities, investment recommendations, holdings, account balances, credentials, private repository links or production data.

## Read test

The following files describe the same latest synthetic observation:

- [Latest run (Markdown)](feed/latest_run.md)
- [Latest run (JSON)](feed/latest_run.json)
- [Market candidates (CSV)](feed/market_candidates.csv)
- [Entry lifecycle (CSV)](feed/entry_lifecycle.csv)
- [Source health (CSV)](feed/source_health.csv)

Initial marker: `HELLO-WORLD-000`. The first successful workflow replaces it with a unique marker containing the GitHub run ID and attempt number. Compare the run ID across files. The generated `data_status` describes the synthetic data, not the GitHub Actions conclusion. Check the Actions run separately.

## Live update test

1. Commit all files, including `.github/workflows/connectivity-test.yml`, to the default branch of this public test repository.
2. In GitHub, open **Actions > SHCS Research - Connectivity Test > Run workflow**.
3. Choose the default branch. Leave `simulate_failure` unchecked and click **Run workflow**.
4. On success, the workflow generates and checks the fictional feed, uploads the `synthetic-research-feed` artifact and commits only the generated `feed/` files. Refresh the repository to see the new marker.
5. To test detection of a red run later, start the workflow with `simulate_failure` checked. It fails intentionally before generation; the last published feed remains unchanged.

No cron, private integrations, paid API, access token entered by the user, or external data source is needed. The workflow uses its built-in GitHub token with `contents: write` solely to commit the synthetic feed to this test repository. If repository policies prevent that write, the workflow stops; do not loosen organization-wide restrictions. Never run this workflow in a production repository or put private data in this public sandbox.

## Local verification (optional)

Python 3, standard library only:

```
python3 -m unittest discover -s tests -v
```

## What an independent reader should test

Use the public repository page and the raw file links. Check the current marker, synthetic row counts, optional vs. required sources, and the GitHub run conclusion. Then repeat after a new successful run. A red run must not be confused with the last successful published feed.

For a repository `OWNER/REPO` with default branch `main`:

- Raw JSON: `https://raw.githubusercontent.com/OWNER/REPO/main/feed/latest_run.json`
- Raw Markdown: `https://raw.githubusercontent.com/OWNER/REPO/main/feed/latest_run.md`
- Actions: `https://github.com/OWNER/REPO/actions`
- Runs API: `https://api.github.com/repos/OWNER/REPO/actions/runs?per_page=5`

Public source files and public run metadata are the main connectivity tests. Direct artifact downloads may require GitHub sign-in or authorized API access. Do not expose private data or bypass access restrictions if a reader cannot retrieve a file.
