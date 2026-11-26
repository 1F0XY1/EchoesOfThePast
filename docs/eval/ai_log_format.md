# AI event log format

**Version:** schema 1 (T21, drafted 23 Nov 2026; not yet in the repo)
**Suggested place:** `docs/eval/ai_log_format.md`
**Used by:** the logger (T21), the arbiter (T18), the states (T19, T20), the run controller (T37), the scoring definitions (T40) and the scoring scripts (T41, T59).

Change log (newest first):
- 2026-11-26: event arbiter v1 (T18): record `EVENT_CLEARED` added; arbiter rows and detail keys described from the DEV logs of 26 Nov 2026 (section 3.1).
- 2026-11-23: schema 1 drafted (T21).

## 1. Files

- One file per run, in `Saved/AILogs/` (editor and Standalone: `<project>/Saved/AILogs/`).
- File name: `<run_id>.csv`. `run_id` = `<scenario>_<version>_seed<seed>_<start time>`, for example the shape `SC1_Full_seed7_2026.12.14-10.32.05`. The start time makes every name unique, so a repeated run never appends to or overwrites an earlier one.
- The logger never overwrites a file: creating a file that exists fails loudly.
- Plain text, UTF-8 without BOM, comma separator, `.` as decimal point (independent of the Windows region setting), one header line, one row per record.
- Raw logs are never edited, cleaned or overwritten. Evaluation logs are copied unchanged into `logs/<version>/` in the repo (`logs/baseline`, `logs/naive`, `logs/full`, `logs/pilot`, `logs/scaling`). Analysis scripts read them and write results to new files in `results/`.

## 2. Columns

Scripts read columns **by header name**, never by position, so a column can be added later without breaking them.

| Column | Type | Meaning |
|---|---|---|
| `time_s` | float | Game time in seconds since the level started (**Get Game Time in Seconds**; stops when paused) |
| `seq` | int | Row number within the run, from 0, no gaps. Orders rows written in the same frame |
| `run_id` | text | Same on every row of a file (see section 1) |
| `scenario` | text | `SC1` to `SC5` for the five evaluation scenarios, `STRESS` for the scaling map, `DEV` for development play |
| `version` | text | `Baseline`, `Naive` or `Full` (T36 makes this an enum; logged by name) |
| `seed` | int | Seed of the run; `0` in DEV |
| `record` | text | What kind of row this is: an `E_LogRecord` name (section 3) |
| `npc_id` | text | `GetNPCId` of the NPC (for example `D01`); empty for run rows |
| `role` | text | `E_AIRole` name; empty for run rows |
| `event` | text | `E_AIEvent` name (for example `ENEMY_SEEN`); empty when the row is not about an arbiter event. `None` is never written |
| `priority` | int | Priority of `event` from `DT_EventPriority`; empty when `event` is empty |
| `from_state` | text | `E_AIState` name; only on state rows |
| `to_state` | text | `E_AIState` name; only on state rows |
| `target_id` | text | `GetNPCId` of the target or source actor; `Player` for the player (what GetNPCId returns for the player, as seen in the DEV logs of 26 Nov 2026) |
| `detail` | text | Free text. Pairs written as `key=value` separated by `;`. Commas, quotes and line breaks are replaced by the logger |
| `ai_ms` | float | Empty until T33 (AI time comes from Unreal Insights in T81) |
| `fps` | float | `1 / Get World Delta Seconds` at the moment of the row. Approximate; performance results come from Unreal Insights (T81) |

All enum values are written by their display name, never by number. Rows in `DT_EventPriority` and `DT_AllowedTransitions` use the same names, so the check script and the scoring scripts can compare them.

## 3. Record types (`E_LogRecord`)

| Record | Written by | Columns filled |
|---|---|---|
| `RUN_START` | Logger, first row of every file | detail: `map=...;schema=1` |
| `RUN_END` | Logger, last row | detail: `reason=...` (`PIE_STOP`, `LEVEL_END`; T37 adds `SUCCESS`, `FAIL`, `TIMEOUT`) |
| `PARAMS` | Controller on possess (T21) | npc_id, role, detail: the parameter values in use, as `key=value;...` |
| `PERCEPTION` | Perception handler (T16, wired in T21) | npc_id, role, target_id, detail: `SIGHT_GAINED`, `SIGHT_LOST` or `HEARD;tag=...` |
| `NOTE` | Test keys only | detail |
| `EVENT_POSTED` | Arbiter `PostEvent` (T18) | event, priority, target_id (source), detail: `id=...;dist=...;<free text>` |
| `EVENT_ACCEPTED` | Arbiter (T18): the event becomes the active event | event, priority, target_id, detail: `id=...` |
| `EVENT_QUEUED` | Arbiter (T18): the event loses to the active event and waits | event, priority, target_id, detail: `id=...;behind=<active event>;rule=...` |
| `EVENT_EXPIRED` | Arbiter, staleness (T18): a queued event older than `T_stale` is dropped | event, priority, target_id, detail: `id=...;age=...` |
| `EVENT_PREEMPTED` | Arbiter (T18): the active event is replaced and discarded | event (the old one), priority, target_id, detail: `id=...;by=<new event>;rule=...` |
| `EVENT_CLEARED` | Arbiter `ClearActiveEvent` and `ResetArbiter` (T18) | `ClearActiveEvent`: event, priority, target_id of the cleared event, detail: `id=...;reason=...`. `ResetArbiter`: event, priority and target_id empty, detail: `reset;reason=...;dropped=n` |
| `STATE_CHANGE` | `SetAIState` (T19) | event (the active event, if any), from_state, to_state, detail: reason |
| `ILLEGAL_TRANSITION` | `SetAIState` (T19) | from_state, to_state, detail: reason |

Later tasks add records (for example token, recovery, watchdog and stuck records in T28, T33, T34, T35). New enumerators go at the **end** of `E_LogRecord`, and each gets a row in this table and in `RECORDS` in `check_ailog.py`.

T18 issue #100 names `PREEMPTED`; this format uses `EVENT_PREEMPTED` so all arbiter records start with `EVENT_`.

### 3.1 Arbiter detail keys (T18)

Taken from the DEV logs of 26 Nov 2026 (`Saved/AILogs/DEV_Full_seed0_20261126-170443.csv`, `-170515`, `-170534`, `-172502`). Each NPC has its own arbiter, so `id` counts per NPC.

| Key | On records | Meaning |
|---|---|---|
| `id` | all `EVENT_*` except a reset | Number of the event in this NPC's arbiter, given when it is posted. Links the POSTED row to its later ACCEPTED, QUEUED, PREEMPTED, EXPIRED or CLEARED row |
| `dist` | `EVENT_POSTED` | Distance in cm from the NPC to the source location. `0.0` when the event has no source (for example ALARM, PERIODIC from the test keys) |
| `age` | `EVENT_EXPIRED` | Seconds since the event was posted. Staleness is checked every 0.25 s, so `age` can be up to about 0.25 s above `T_stale` |
| `by` | `EVENT_PREEMPTED` | Event type of the new event that replaced this one |
| `behind` | `EVENT_QUEUED` | Event type of the active event this one lost to |
| `rule` | `EVENT_PREEMPTED`, `EVENT_QUEUED` | Which rule decided: `priority` (lower number wins), `recent` (same priority, posted in a later frame wins), `nearest` (same priority and frame, smaller `dist` wins), `order` (same priority, frame and distance, posted first wins). `order` has not appeared in a log yet |
| `reason` | `EVENT_CLEARED` | Why the event was cleared or the arbiter reset (for example `test_U`, `test_Y` from the test keys) |
| `reset` | `EVENT_CLEARED` | Flag (no value): the row comes from `ResetArbiter`, not `ClearActiveEvent` |
| `dropped` | `EVENT_CLEARED` (reset) | Number of queued events dropped by the reset |
| `tag` | `EVENT_POSTED`, `PERCEPTION` | Noise tag of a hearing stimulus, for example `tag=Noise` |

Free text without `=` may follow the keys on `EVENT_POSTED` to say where the event came from: `sight` (perception), `test`, `test far`, `test near`, `test later`, `test far again` (test keys in `Lvl_Core_Test`). Scripts should not rely on this text.

## 4. What the scoring needs from the log (for T40)

Not results; only which rows each scenario's success condition will read.

| Scenario | Rows it relies on |
|---|---|
| SC1 Detection and loss | `PERCEPTION` SIGHT_GAINED / SIGHT_LOST, `STATE_CHANGE` Patrol>Chase, Chase>Search, Search>Patrol with `time_s` |
| SC2 Navigation disruption | `STATE_CHANGE`, plus watchdog and stuck records from T34 |
| SC3 Conflicting stimuli | `EVENT_POSTED` order, `EVENT_ACCEPTED`, `EVENT_PREEMPTED`, `EVENT_EXPIRED`, final `STATE_CHANGE`; `seq` for order within a frame |
| SC4 Interrupted actions | `EVENT_*`, `STATE_CHANGE`, token and recovery records from T28 and T33 |
| SC5 Group coordination | token records from T28 |
| All | `RUN_START`/`RUN_END` (a file without `RUN_END` is an incomplete run; T80 decides whether it is invalid), `PARAMS` (shows which parameter values a run used) |
