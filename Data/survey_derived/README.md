# Data/survey_derived/

Street View observations in text form, distilled from the project's read-only survey of May-Aug 2024 imagery. No images, faces, number plates or private addresses are kept; values the survey did not state are `unknown`.

| File | Contents |
|---|---|
| [`conventions.md`](conventions.md) | Human-readable summary: marking, footpath and kerb conventions per road group, with counts and caveats |
| `markings_observations.json` | One record per camera site: marked or unmarked, centre and edge lines, zebras, kerb paint |
| `footpath_observations.json` | Footpath and kerb presence, material and qualitative height |
| `sign_observations.json` | Visible road and shop signs (text as read) |

Read by `Tools/make_markings.py`, `Tools/footpaths.py` and the rules in `Data/markings_rules.json` and `Data/footpath_rules.json`.
