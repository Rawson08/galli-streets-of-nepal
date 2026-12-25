# pipeline/sketchfab/: licence-safe asset search and staging

These tools found and vetted the Sketchfab models used by the game. They only accept **downloadable** models under **CC0 or CC BY**, and they record provenance for every file. Downloads are treated as data and never executed. Archives are checked for path traversal, symlinks, encryption and size bombs.

| Script / file | Purpose |
|---|---|
| `search.py` | Search the Data API v3 and keep the public evidence (`search_results.json`) |
| `inspect_candidates.py`, `focus.py`, `preview.py`, `preview.ps1` | Rank candidates by licence and build preview sheets |
| `probe.py` | Check authenticated download eligibility. Needs your token: `--token secrets/sketchfab_token.txt` |
| `stage.py` | Download and unpack the selected archives into `<workspace>/assets_staging/sketchfab` |
| `provenance_audit.py`, `report.py`, `validation.json` | Audit source and material names, and report what was staged and skipped |
| `retire.py`, `recover.py`, `quarantined*.json` | Quarantine anything suspicious (for example a game rip) into `.trash/`, never deleting it |
| `selection.json`, `final_selection.json`, `candidate_decisions.json`, `replacement*.json` | Decisions and their reasons |
| `glm_report_prompt.txt`, `glm_report_draft.txt` | Prompt and draft for an LLM-written summary of the run |

To re-fetch the models the game actually uses, run `python scripts/setup_content.py sketchfab`, which calls `Tools/fetch_sketchfab.py`.
