# secrets/

This folder holds your **personal keys and logins**. Everything here is git-ignored except this README and the `*.example` templates. Never commit a real token. If you leak one by accident, revoke it right away on the provider's site.

**None of these are needed to play the game or to build the C++ code.** You only need them to re-download third-party assets or to run the optional AI text and voice tools.

| File to create | Copy from | Needed for | How to get it |
|---|---|---|---|
| `sketchfab_token.txt` | `sketchfab_token.txt.example` | `Tools/fetch_sketchfab.py`, `scripts/setup_content.py --sketchfab`, `pipeline/sketchfab/*` | See [Sketchfab](#sketchfab-api-token) below |
| `llm_config.json` | `llm_config.json.example` | `pipeline/glm.py` (optional bulk text helper) | See [Local LLM](#local-llm-config) below |
| `.env` | `.env.example` | Optional tool paths and env overrides | Edit the values; see the comments in the file |
| *(no file)* Fab / Epic login | n/a | Fab marketplace assets | See [Fab](#fab-epic-games) below. Fab has no API key; you sign in through the Epic Games Launcher |
| *(no file)* Hugging Face | n/a | Gated voice models in `pipeline/voice` | Optional. Run `huggingface-cli login`, or set `HF_TOKEN` in `.env` |

## Sketchfab API token
1. Create a free account at <https://sketchfab.com>.
2. Open **Settings > Password & API**: <https://sketchfab.com/settings/password>.
3. Copy the **API Token**.
4. `copy secrets\sketchfab_token.txt.example secrets\sketchfab_token.txt`, then replace the placeholder line with your token. The file should hold one line with no spaces.
   - Alternatively, set the `SKETCHFAB_TOKEN` environment variable.
5. The scripts **never print the token**. They only download models whose licence is CC0 or CC BY and that are marked downloadable. Each model's licence is re-checked through the API before download.

## Fab (Epic Games)
Fab assets (for example the "HighPoly Tree Model" pack) **cannot be downloaded by script**. Fab requires your own Epic account, and its licence does not allow re-hosting the files. To get them:
1. Install the **Epic Games Launcher** and sign in.
2. Open each Fab listing linked in [`docs/GETTING_CONTENT.md`](../docs/GETTING_CONTENT.md#fab-assets) and click **Add to My Library**. These are free assets.
3. In the launcher, go to **Library > Fab Library**, then **Add to project > GalliPoC**. Alternatively, use the Fab plugin inside the editor.
4. `python scripts/setup_content.py --check` tells you which Fab items are still missing.

## Local LLM config
Optional. It is only used by `pipeline/glm.py` to draft bulk text such as generic shop names. Any **OpenAI-compatible** server works:
- [LM Studio](https://lmstudio.ai): start its server and use `http://localhost:1234/v1`.
- [Ollama](https://ollama.com): use `http://localhost:11434/v1`.
- A hosted endpoint: use its base URL and your API key.

Copy `llm_config.json.example` to `llm_config.json`. Then fill in `base_url`, `api_key` and `model`; the `model` value is the exact id that `GET <base_url>/models` reports.

## Unreal Engine per-machine settings
Unreal sometimes writes device tokens into `Config/DefaultEngine.ini`, for example `[AndroidFileServerEditor] SecurityToken=`. This repo ships that value empty. If the editor fills it in, **do not commit that line**. `Config/UserEngine.ini` is git-ignored for this kind of local setting.
