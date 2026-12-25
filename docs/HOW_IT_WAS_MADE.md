# How this game was made (with a lot of AI)

Galli was made by one person from Butwal directing several AI models. Most of the code, many models and most of the documentation in this repo were written by AI. We'd rather say so plainly than have you guess.

## Who did what

| Who | Role |
|---|---|
| **A person from Butwal** | The idea, the direction and the local knowledge. Chose the places, tested the game, corrected wrong streets, bridges and heights, and made the licence and privacy decisions |
| **Claude** (Anthropic) | The browser game. For the Unreal version: the map pipeline, the building, street and clutter generators, and most of the C++ code |
| **OpenAI models** (ChatGPT, Codex) | Reusable parts in [`Art/dot`](../Art/dot/), street survey notes and character zones, road surfaces, the first street furniture of the browser game, and polishing of the Unreal maps |
| **GLM** (run locally) | Bulk text work: names, signs and translations |

## Rules that kept it honest
- **Evidence first.** A map pin is not proof. Estimates are labelled in the `basis` fields.
- **Fail closed.** The building generators stop, rather than overwrite surveyed buildings with generic guesses, when survey evidence is missing or unreviewed. See [Character gate](GETTING_CONTENT.md#the-character-gate).
- **Never delete.** Tools move old output aside.
- **Licences are checked per asset**, and listed in [CREDITS.md](../CREDITS.md).

## What to expect from AI-written code
Some of it is dense, and some comments are terse work notes. AI-assisted contributions are welcome. You are responsible for what you submit: run it, check it, and say how you tested it.
