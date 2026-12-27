# Ex Nihilo: Sequentia, unofficial Marrow port

A fresh Blood port of [Ex Nihilo: Sequentia](https://github.com/NovaMachina-Mods/ExNihiloSequentia) (NovaMachina-Mods, branch 1.20, commit `02f5f561782515302807901d696b48a489e8f1a0`) for **Marrow** on **Minecraft 26.4.1**. Built to go with the Star Technology port, which lives in its own repository.

**Licence: CC BY-NC-SA 4.0** (`LICENSE`) — no commercial use, and that goes for any pack that includes it. The upstream code is CC BY-NC-SA 4.0; the upstream artwork is All Rights Reserved, so its files were not opened or copied. Every texture and model here is newly drawn by `tools/make_exnihilo.py`.

Not made, endorsed or supported by the original authors. AI-assisted.

## What is in this folder

| Path | What it is |
|---|---|
| `mods/exnihilosequentia/` | The mod: Blood sources, generated tables, assets, data and the `NOTICE.md` |
| `data/exnihilo.json` | Ids, numbers and recipes read from upstream and Star Technology's changes to them |
| `tools/extract_exnihilo.py` | Writes `data/exnihilo.json` from the two checkouts |
| `tools/make_exnihilo.py` | Writes the tables (`tables_gen.blood`), models, textures and block/item data from `data/exnihilo.json` |
| `tools/make_exnihilo_scenarios.py` | Writes the `marrow mc-driver` scenarios under `mods/exnihilosequentia/tests/e2e` |
| `tools/art_helpers.py` | The 32px drawing helpers `make_exnihilo.py` uses |
| `docs/` | Preview sheets and in-game pictures |

The Python generators and `data/exnihilo.json` are kept locally and are not tracked in git; the mod (`mods/exnihilosequentia/`), its generated assets/data and docs are.

## Features

- **Sieves** (11 woods): mesh, 10 shakes, sieves within two blocks work together, water changes the results, sneak-click with an empty hand returns the mesh. Results are Star Technology's list plus the Ex Nihilo defaults it keeps. Results from mods that are not installed are skipped.
- **25 hammers and 25 crooks** with the original tiers and the pack's durability. Silkworms infest leaves and spread. Seeds and spores turn dirt and netherrack. Sneak-clicking grass with an empty hand gives pebbles.
- **Crucibles and barrels:** heat from the block below, water from leaves, lava from stone. Barrels catch rain and hold a bucket. Wooden ones refuse lava. Wooden buckets (from the separate wooden bucket port) work on both.
- Item tags `crook`, `hammer`, `pebbles`, `sieves`, `crucibles`, `barrels` and `mesh`. Buckets of witch water and sea water exist, filled from Star Technology's own barrel (`gtceu:barrel`).
- **Start island and empty worlds** (`island.blood`): not from Ex Nihilo or Star Technology. Every overworld chunk generated while the mod is loaded is cleared to air at the end of its decoration (`on_chunk_decorate`, top-layer stage), so a new world is air all the way down; heightmaps are reset with it. On the first join of a new overworld it builds the classic Skyblock main island (v2.1 main island from the Minecraft Wiki `Skyblock/Blueprints` page) with one oak tree at y 64, the only blocks in the world, and moves the player and the world spawn onto it. It happens once per world. Chunks already saved in a world made before this hook existed keep their terrain.

**Missing:** witch water and sea water as fluids in the world; bottles; the barrel jobs Star Technology switches off (compost, mixing, mob spawning); dolls, end cake and metal pieces, which the pack also removes; hoppers and pipes; wooden tools as fuel. A sieve shows the same grains whatever is inside. Machine outlines are full cubes. The nether sieves and crucibles use the wooden ones' strength and sound.

## Build and test

```bash
# regenerate data (needs an ExNihiloSequentia 1.20 checkout and a Star-Technology checkout)
python3 -I tools/extract_exnihilo.py <ExNihiloSequentia> <Star-Technology>
# regenerate tables, models, textures (idempotent)
python3 tools/make_exnihilo.py
# generate the game scenarios
python3 tools/make_exnihilo_scenarios.py
# unit tests on the 0.3.14 SDK / Minecraft 26.4.1
marrow test mods/exnihilosequentia --sdk ~/.local/share/marrow/runtimes/0.3.14/sdk
```

In the game on 26.4.1 there are scenarios in `mods/exnihilosequentia/tests/e2e`; each file has an `expect` list to compare with the `ST_` lines in the server log. `ores.json` needs the core Star Technology mod in the pack and `island_void.json` needs `--world`. Pictures: `docs/exnihilo_sieves_ingame.png`, `docs/exnihilo_crucibles_ingame.png`, `docs/exnihilo_textures.png`, `docs/start_island.png`.

## Known problems

- Minecraft's client briefly shows a held block as placed when you click a sieve or crucible, because Marrow 0.3.14 gives mods no client-side say. When the server was several seconds behind in overloaded test runs, a block could really be placed in front of the machine. The mod refuses most of these clicks. With no lag it did not happen.
- Marrow 0.3.14 ignores `suppress_vanilla_drops` for vanilla blocks, so hammers and crooks cancel the break and remove the block themselves.

## Licensing

- Port code and generated tables: CC BY-NC-SA 4.0 (`LICENSE`, kept in `mods/exnihilosequentia/LICENSE` too).
- Textures and block models: new drawings; the original artwork is All Rights Reserved and was never opened.
- Sieve results come from Star Technology's scripts (MIT, copyright (c) 2023 trulyno).
- `island.blood` is based on the Minecraft Wiki `Skyblock/Blueprints` page's v2.1 main island.
