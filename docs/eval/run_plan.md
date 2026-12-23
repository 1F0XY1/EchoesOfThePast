# Run plan for the evaluation harness

**Task:** T37, T38. **Status:** 23 Dec 2026. The harness and the player stand-in are built and tested on the two test maps only. The maps of SC1 to SC5 and their timeouts do not exist yet. Frozen with the rest of the evaluation in T76.
**Used by:** T42 (pilot runs), T76 (freeze), T77 to T80 (recorded runs).
**See also:** `docs/eval/ai_log_format.md` (log rows, checks 3.15 and 3.16), `docs/eval/scoring_oracle.md` (validity rules V1 to V7), `docs/design/ai_spec.md` section 3 "Harness (T37)".

Change log (newest first):
- 2026-12-23: design rule for the hide point changed after the sight fix (9).
- 2026-12-23: player stand-in (T38): route stream built (2.1), `TEST2` (7.1), `check_standin.py` (8), how to use the stand-in on a map (9).
- 2026-12-22: first version (T37).

---

## 1. Purpose

Every run is defined by a scenario, a version and a seed. This file says which seeds are used, in which order the runs are played, how to start, resume and check them, and where the logs go. No result is in this file.

## 2. Seeds

Source: `DT_Seeds` (`docs/design/Tables/DT_Seeds.csv`).

| Set | Rows | Seeds | Use |
|---|---|---|---|
| `Eval` | E01 to E30 | 1 to 30 | Recorded evaluation runs, the same seeds for every version |
| `Pilot` | P01 to P10 | 101 to 110 | Pilot runs and tuning (T42), harness tests |

- A pilot seed is never an evaluation seed, so tuning never sees the test seeds.
- Fallback if time runs short: 20 seeds, E01 to E20, for every version (`FirstSeedIndex` 1, `SeedCount` 20).
- Seed 0 is for DEV play. A harness run with seed 0 is aborted.

### 2.1 Random streams

Each purpose has its own stream, so a change in one does not shift the others.

| Purpose | Stream seed | State |
|---|---|---|
| Spawn places | seed x 16 + 1 | built (T37) |
| Schedule (event times) | seed x 16 + 2 | built (T37) |
| Route of the scripted player | seed x 16 + 3 | built (T38): first the route, then the points `start`, `show`, `hide` |
| Obstacle | seed x 16 + 4 | reserved (T54) |
| AI of one NPC | seed x 1000 + role number (D 100, A 200, C 300, other 900) + digits of its id | built (T37), logged as `stream=` in `PARAMS` |

The same scenario and seed give the same set-up in every version (`check_repeat.py` checks it). The run itself is not frame-exact: movement and timers depend on the frame rate.

## 3. Run order

Scenario, then seed, then version: all versions of the first seed, then all versions of the next seed, and so on. Reason: Full is compared with the other versions on the same seed (McNemar), so if a batch stops early, the seeds already played are complete pairs.

## 4. Starting a batch

1. Open `/Game/Harness/Maps/L_Harness_Start`, select the actor `BatchStarter` and set Details > Batch:

| Field | Meaning |
|---|---|
| `Scenarios` | Row names of `DT_Scenarios`, for example `TEST` |
| `Versions` | `Baseline`, `Naive`, `Full`, spelled exactly, in the order they are played. Baseline is a stub until T53 and is not evaluated |
| `SeedSet` | `Eval` or `Pilot` |
| `FirstSeedIndex` | First index of the set (1 = E01 or P01) |
| `SeedCount` | Number of seeds; 0 = all from `FirstSeedIndex` on |
| `StartAtRun` | 1 = from the beginning; a higher number skips the runs before it (section 6) |

2. Save the map.
3. Start it as a separate game. The batches of 22 Dec 2026 were started with this command:

```powershell
& "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" "C:\UE5_projects\EchoesOfThePast\EchoesOfThePast.uproject" "/Game/Harness/Maps/L_Harness_Start" -game -log -windowed -ResX=960 -ResY=540
```

The game plays every run and closes by itself after the last one. It writes one log per run and one manifest `BATCH_<batch id>.txt` to `Saved/AILogs/`. Starting it with Play > Standalone Game in the editor has not been tried with a batch.

Do not run anything else that is heavy (editor play sessions, a second batch) at the same time. At a very low frame rate a timer can fire late by part of a frame. Example: in `DEV_Full_seed0_20261222-205002`, recorded in the editor while a batch was running, one Search ended after 10.002 s. The checker reports an error, because its limit is `T_search` + 2 s without a tolerance.

If the settings are wrong, the game prints a red `BATCH ERROR: <text>` and plays nothing: batch already running, unknown scenario, scenario without a map, unknown version, empty seed, nothing to run, `StartAtRun` outside the list, or manifest not written. These messages are not tested yet.

## 5. One run by hand

Open the scenario's map with the run options:

```powershell
& "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" "C:\UE5_projects\EchoesOfThePast\EchoesOfThePast.uproject" "/Game/Harness/Maps/L_HarnessTest?Scenario=TEST?Version=Full?Seed=101?SeedSet=Pilot?SeedIdx=1?Run=1/1" -game -log -windowed
```

- `Scenario`, `Version` and `Seed` are required. Without `SeedSet` the setup row says `seedset=Manual`.
- The log ends by itself, but the game stays open: close it.
- A map opened without `Scenario` is a normal DEV run.

## 6. Stopping and resuming

- **Stop:** close the game window. The current run ends with `RUN_END reason=aborted;why=Quit` and no further run starts.
- **Resume:** set `StartAtRun` to the run that was cut off and leave all other fields unchanged, or add `?StartAtRun=<n>` after the map name in the command of section 4. The aborted run is then played again.
- The resumed batch has a new batch id and a full manifest. `check_repeat.py` reports the skipped runs as `MISSING` in the new manifest, and the runs never played as `MISSING` in the old one. That is expected. Keep both manifests.

## 7. How a run ends

| `RUN_END` | When | Counted |
|---|---|---|
| `complete` | The scenario is over (`CompleteRun`) | valid if the other validity rules hold |
| `timeout` | `RunTimeout` was reached | valid if the other validity rules hold: when the harness worked, a timeout counts as incorrect AI behaviour, not as an invalid run |
| `aborted;why=<text>` | Run error (codes in `ai_log_format.md` section 3), or the window was closed | excluded (V7) |
| no `RUN_END` | Crash | excluded (V1) |

After a run error the batch is built to go on with the next run (not tested yet). After a crash it cannot: resume it as in section 6.

### 7.1 RunTimeout

- The value is in `DT_Scenarios`: one per scenario, the same for every version and seed.
- It must be longer than the latest planned event of the scenario.
- It is set in the task that builds the map (SC1 T39, SC2 T54, SC3 T55, SC4 T56, SC5 T57) and frozen in T76. Until then it is 0, and the controller refuses the run (`no_timeout`).
- `TEST` has 45 s. This is a test value, not an evaluation limit, and it does not follow the rule above: with seed 103 the last event is planned at 48.96 s, so that run ends in `timeout`. This also tests the timeout.
- `TEST2` (`L_StandInTest`, the stand-in test map) has 60 s. This too is a test value, not an evaluation limit.

## 8. After a batch

1. Check every log, then the batch (from the repo root):

```powershell
Get-ChildItem Saved/AILogs/TEST_*.csv | ForEach-Object { python tools/scoring/check_ailog.py $_.FullName }
```

```powershell
python tools/scoring/check_repeat.py --manifest Saved/AILogs/BATCH_20261222-204703.txt Saved/AILogs
```

   Use the name of your own manifest, and repeat `--manifest` for more batches. Every run must be `ok` and every seed `MATCH`. `ok` does not mean that the run is valid: read the `RUN_END` reason printed next to it.

   In runs with the player stand-in, also check that it did the same in every version:

```powershell
python tools/scoring/check_standin.py --batch 20261223-170117 Saved/AILogs
```

   Every seed must be `MATCH`. A `WARNING V6` of `check_ailog.py` means that the stand-in did not finish its show or hide move: judge that run by rule V6.

2. Copy the logs and the manifest unchanged: pilot runs to `logs/pilot`, recorded runs to `logs/baseline`, `logs/naive` or `logs/full`. A manifest covers several versions, so put a copy in the folder of each version in it.
3. Never edit, clean or overwrite a log or a manifest. Results go to new files in `results/`.
4. Invalid runs are listed with their reason in the exclusion table (`scoring_oracle.md` section 9.2).

## 9. The player stand-in on a map (T38)

The stand-in plays the player's part in a run, from the seed. `L_StandInTest` is a working example.

1. Place `BP_StandInLeg` actors. Set `Kind` (`start`, `show` or `hide`), `Points` (relative to the actor) and `Radius` (the end point is drawn within +-`Radius` cm in x and y around the last point). Every route needs one leg of each of the three kinds.
2. In the map's `BP_ScenarioController` set, under StandInSetup:

| Field | Meaning |
|---|---|
| `UseStandIn` | On: harness runs of this map use the stand-in |
| `StandInInDev` | On: a normal Play run uses it too. Off: you play yourself |
| `StandInInvulnerable` | On: it takes no damage until its `Die` action |
| `StandInRoutes` | One entry per route, each with its legs. The seed picks one |
| `StandInScript` | One step per event kind: `Kind`, `Action` and, for `Attack`, `Swings` |

3. Add the event kinds to `Schedule`. `After` names an event earlier in the list; the time is then counted from that event.
4. The stand-in writes the `SCENARIO` marks of the kinds in its script. The Level Blueprint must not mark them again; it still handles the other kinds and calls `CompleteRun`.
5. After moving a wall, rebuild the NavMesh (Build > Build Paths) and save the map before a run.

Design rules found in the tests of 23 Dec 2026:

- Put the hide point where a defender cannot see it from its way to the place where it last saw the stand-in, nor from that place. It may be closer than `EngageRadius`: since the fix of 23 Dec 2026 a defender does not attack a target it does not see (`ai_spec.md` section 3, "Sight before attack"). Builds before that (no `sight_rule=1` in `PARAMS`) need more than `EngageRadius` (1000 cm).
- Leave enough time between `show` and `hide`. If `hide` starts before the show move has ended, that move ends `interrupted`.
- Use as few points per leg as possible: the stand-in brakes at each one, and pathfinding goes round walls by itself.
