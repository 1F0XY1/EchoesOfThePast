# AI event log format

**Version:** schema 1 (T21, drafted 23 Nov 2026; not yet in the repo)
**Suggested place:** `docs/eval/ai_log_format.md`
**Used by:** the logger (T21), the arbiter (T18), the states (T19, T20), the run controller (T37), the scoring definitions (T40) and the scoring scripts (T41, T59).

Change log (newest first):
- 2026-12-23 (sight before attack): new `STATE_CHANGE` reason `sight_blocked` (3.2); new last `PARAMS` key `sight_rule=1` (section 3); sight checks (3.17). Logs without the key do not change.
- 2026-12-23 (T38): player stand-in. New record `PLAYER_ACTION` (section 3); setup-row keys `standin`, `route`, `p.start`, `p.show`, `p.hide`, `invuln`; `run_error` codes `bad_schedule`, `standin_no_route`, `standin_no_nav`, `standin_spawn_failed`, `standin_no_controller`; a scheduled event can be timed after an earlier one (`After`); scenario `TEST2` (section 2); `ENGAGED` also for a hit by the stand-in; stand-in checks and `check_standin.py` (3.16); the marks `show` and `hide` of E1 are built (section 4). Logs without a stand-in do not change.
- 2026-12-22 (T37): run controller. New record `SCENARIO` (setup row and event marks, section 3); harness `RUN_END reason=complete|timeout|aborted` with `why=`; `NOTE run_error` (section 3); scenario `TEST` (section 2); `PARAMS` key `stream`; batch manifest `BATCH_<batch id>.txt` (section 1); run-controller checks and `check_repeat.py` (3.15); the random part of the Search time is drawn from the NPC's seeded stream (3.2); E1 (record and setup row), E2 and E6 are built (section 4). DEV files change only by the `stream` key.
- 2026-12-14 (T36): with `leases=off`, `TOKEN_RELEASED` `target_gone` or `target_dead` for a dead holder is no longer an error (3.5): the token it kept is released when the target goes, for example when key P reloads the level. No new record, key or code.
- 2026-12-14: scoring definitions (T40): section 4 now points to `docs/eval/scoring_oracle.md` and lists the planned fields E1 to E8 (record `SCENARIO`, `RUN_END` harness reasons, `NOTE lkl_reached`, record `TARGET_SET`, seeded randomness, Baseline rows, checker error labels). No record, key or check changed in the logger or in `check_ailog.py`.
- 2026-12-13 (T35 fix): new reason codes `target_dead`, `target_unreachable` (and `target_gone`) on Attack > WaitCircle and `TOKEN_RELEASED` from the target watchdog (walk-in ended); `ENGAGE_END reason=target_gone`; `EVENT_POSTED` TARGET_INVALID for a gone target has an empty target_id and the old id in the detail key `tgt` (3.1); `EVENT_EXPIRED` `why=source_gone` (a queued ENEMY_SEEN whose source was destroyed); `GetNPCId` writes `None` for a destroyed actor; checker changes in 3.3, 3.5 and 3.7. Logs up to `DEV_*_20261213-175420` were written before some or all of these fixes.
- 2026-12-13: target watchdog (T35): records `INVALID_TARGET` and `RETARGET` (section 3); keys `why`, `inst`, `for`, `from` (3.1); codes `retarget`, `target_invalid`, `ignored_invalid`, `retargeted`, `no_target`, `target_valid`, `target_gone` and burst `end=target_gone` (3.2); target checks (3.14); `tgtwd` gating (3.13); a TARGET_INVALID change at the end of an attack is not held to `T_dwell` (3.10); SC2 and SC4 rows (section 4). New `PARAMS` key `T_unreach`. DEV logs `DEV_*_20261213-1705*` to `-1707*` are from the first T35 build (an attack swing could still start on a destroyed player, fixed the same day).
- 2026-12-12: T36 fix: with recovery off (`recov=off`) the end of a hit reaction no longer writes `RECOVERY_END` (the T36 build wrote it with `took=` = game time); `RECOVERY_START`/`RECOVERY_END` with `recov=off` is now an error (3.13). Logs `DEV_*_20261212-202929`, `-202954` and `-203020` were written before this fix.
- 2026-12-12: version switch (T36): `version` is now the enum `E_AIVersion` (Baseline, Naive, Full), fixed for the whole run; `RUN_START` and `PARAMS` carry the version flags (keys `arb`, `commit`, `dwell`, `recov`, `stuck`, `leases`, `engprio`, `tgtwd`, `scripted`), `PARAMS` also `version`; `tokens_ready` has `engprio`; `EVENT_PREEMPTED rule=latest` (3.1); NOTE `recovery_off`, `baseline_stub`, `version_error` (3.2); version checks and layer gating (3.13). No new record.
- 2026-12-12: T34b blocked walk-in: `STUCK` in Wait/circle with keys `src=approach_failed` and `fails` (3.1), stage 3 action `chase`, NOTE `engage_unblocked` (3.2); stuck checks for these rows (3.12). No new record or `PARAMS` key.
- 2026-12-12: T34 fix: NOTE `stuck_goal_kept` (3.2); a STUCK incident can now span a change of destination, so `dist` may refer to the new destination. No new record, key or `PARAMS` key; checks unchanged.
- 2026-12-09: stuck navigation watchdog (T34): records `STUCK` and `STUCK_END` (section 3); keys `stage`, `action`, `dist`, `moved`, `for`, `alt`, `after`, `stages`, `to` and `took`, `state` on `STUCK_END` (3.1); reason `stuck_fallback` and NOTE `detour_reached` (3.2); stuck checks (3.12); SC2 row updated (section 4). New `PARAMS` keys `StuckMinProgress`, `StuckMinMove`, `StuckArriveTol`, `StuckAltRadius`.
- 2026-12-08: recovery protocol (T33): records `RECOVERY_START` and `RECOVERY_END` (section 3); keys `action`, `move`, `token`, `again`, `took`, `state` (3.1); `attack_interrupted` now comes from a stagger hit (3.2); two 3.7 rules apply only to logs without `RECOVERY_START`; recovery checks (3.11); SC4 row updated (section 4). No new `PARAMS` key.
- 2026-12-08: minimum dwell time (T32): `EVENT_QUEUED` `rule=dwell`, `EVENT_POSTED` free text `test_R1` to `test_R4` (3.1); dwell checks (3.10); SC1 and SC3 rows updated (section 4). No new record and no new `PARAMS` key.
- 2026-12-08: commitment windows (T31): `EVENT_QUEUED` `rule=commitment` and `behind=None`, `EVENT_POSTED` free text `test_M` (3.1); commitment checks (3.9); SC4 row updated (section 4). No new record and no new `PARAMS` key. ALLY_DIED is no longer sent to an NPC without a controller (the test dummy), which never wrote a row.
- 2026-12-05: alarm propagation and cues (T30): records `ALARM_RAISED` and `SHOUT` (section 3); keys `group`, `why`, `loudness`, `range`, `sound`, `dedupe`, `cue`, `marker`, `goal` (3.1); `EVENT_POSTED` free text `heard;tag=Alarm`, `heard;tag=Alarm;goal=target`, `self;why=test`, `ally_spotted;by=<id>`, `ally_died` (3.1); ALLY_DIED is now posted on death; reason `spot_reached` (Alert > Search look-around), `position_reached` and `alert_done` now only as a fall-back (3.2); T30 checks (3.8). Search lasts `T_search` plus a random 0 to 2 s.
- 2026-12-03: combat feel (T29a, T29b, T28c, T31 early, attack queue; task D): records `ENGAGED`, `ENGAGE_END`, `QUEUE_POS` (section 3); keys `settles`, `shuffles`, `prefr`, `bear`, `extra`, `prio`, `pos`, `ready_slot`, `until`, `first` (3.1); codes `committed`, `engaged_extra`, `player_hit`, engage end reasons and burst `end` values (3.2); checks in 3.7; 3.6 is in the script; SC4 and SC5 rows updated (section 4). New `PARAMS` keys for T29b, T28c and the queue.
- 2026-12-02: attack bursts (T28a, task B): record `TOKEN_RENEWED` (section 3); `held` now counts from the last grant or renewal; `attack_done`/`attack_interrupted` carry `hits`, `burst`, `end` (3.2); new `PARAMS` keys `CircleHoldTime`, `CircleShuffleDeg`, `CircleBandTol` (T29a), `BurstPattern` (values separated by `|`), `BurstGap`, `BurstReach`; leaving WaitCircle adds `settles`, `shuffles` (T29a).
- 2026-12-02: wait/circle (T29): NOTE `fallback_due` (section 3); keys `dist`, `moves` and the fall-back keys (3.1); reason codes `cooldown;target=`, `approach_failed`, `fallback_due`, and `dist`/`moves` on `token_granted`, `no_token`, `target_left_range`, decided at `EngageRadius` (3.2); token checks now in the script (3.5); proposed T29 checks (3.6). New `PARAMS` keys `CircleRadiusMin`, `CircleRadiusMax`, `CircleStepDeg`, `CircleSpacing`, `CircleSpeed`.
- 2026-12-01: attack tokens (T28): records `TOKEN_GRANTED`, `TOKEN_DENIED`, `TOKEN_RELEASED`, `TOKEN_EXPIRED` added (section 3); token detail keys (3.1); token reason codes, `token_granted;target=` replaces `cooldown_done;target=` and `enemy_in_melee;target=` (3.2); proposed token checks (3.5, not yet in `check_ailog.py`); SC4 and SC5 name the TOKEN records (section 4).
- 2026-12-01: attack, hits, stagger and death through the arbiter (T27): reason codes for T20 and T27 added to section 3.2 (checked against the DEV logs of 29 Nov to 1 Dec 2026); `EVENT_POSTED` details `amount=`, `from_damage`, `health_zero` added to section 3.1; T27 checks of `check_ailog.py` described (section 3.4); SC4 relies on HIT/STAGGERED rows and `Attack > WaitCircle` `attack_interrupted`.
- 2026-11-30: weapon trace, damage and death (T24): records `DAMAGE` and `DEATH` added (written by `BPC_Health`, also by the test dummy); reason codes for death added (section 3.2); damage and death checks of `check_ailog.py` described (section 3.3); SC4 relies on `DEATH` and `STATE_CHANGE` > Dead.
- 2026-11-29: defender states part 1 (T19): record `STATE_INIT` added; state rows and reason codes described from the DEV logs of 29 Nov 2026 (section 3.2); SC1 relies on `STATE_INIT`; note on the arbiter's `IsPending` check (section 3.1). `RUN_END` reason text matches the logs (`End Play in Editor`).
- 2026-11-26: event arbiter v1 (T18): record `EVENT_CLEARED` added; arbiter rows and detail keys described from the DEV logs of 26 Nov 2026 (section 3.1).
- 2026-11-23: schema 1 drafted (T21).

## 1. Files

- One file per run, in `Saved/AILogs/` (editor and Standalone: `<project>/Saved/AILogs/`).
- File name: `<run_id>.csv`. `run_id` = `<scenario>_<version>_seed<seed>_<start time>`, for example the shape `SC1_Full_seed7_2026.12.14-10.32.05`. The start time makes every name unique, so a repeated run never appends to or overwrites an earlier one.
- The logger never overwrites a file: creating a file that exists fails loudly.
- Plain text, UTF-8 without BOM, comma separator, `.` as decimal point (independent of the Windows region setting), one header line, one row per record.
- Raw logs are never edited, cleaned or overwritten. Evaluation logs are copied unchanged into `logs/<version>/` in the repo (`logs/baseline`, `logs/naive`, `logs/full`, `logs/pilot`, `logs/scaling`). Analysis scripts read them and write results to new files in `results/`.
- Batch manifest (T37): `Saved/AILogs/BATCH_<batch id>.txt`, one per `StartBatch`, written once, before the first run. `<batch id>` is the start time (`yyyymmdd-HHMMSS`). It is a CSV with the header `batch_id,run,scenario,version,seed_set,seed_index,seed,map` and one line per planned run; `.txt` keeps it apart from the run logs. Copy it unchanged into `logs/` with the logs of its batch. How to run a batch: `docs/eval/run_plan.md`.

## 2. Columns

Scripts read columns **by header name**, never by position, so a column can be added later without breaking them.

| Column | Type | Meaning |
|---|---|---|
| `time_s` | float | Game time in seconds since the level started (**Get Game Time in Seconds**; stops when paused) |
| `seq` | int | Row number within the run, from 0, no gaps. Orders rows written in the same frame |
| `run_id` | text | Same on every row of a file (see section 1) |
| `scenario` | text | `SC1` to `SC5` for the five evaluation scenarios, `STRESS` for the scaling map, `TEST` for the harness test map (T37, never evaluated), `TEST2` for the stand-in test map (T38, never evaluated), `DEV` for development play. Every value except `DEV` is a harness run |
| `version` | text | `Baseline`, `Naive` or `Full`: `AIVersion` (`E_AIVersion`) on the game instance, logged by name. Since T36 it is kept for the whole run (`RunVersion`, set at `RUN_START`), so a switch with key P shows only in the next file |
| `seed` | int | Seed of the run; `0` in DEV. A harness run never has seed 0 (the controller aborts it, `seed_zero`) |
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
| `RUN_START` | Logger, first row of every file | detail: `map=...;schema=1`; since T36 followed by the version flags `arb=on\|off;commit=..;dwell=..;recov=..;stuck=..;leases=..;engprio=..;tgtwd=..;scripted=..` from the `DT_AIVersions` row (3.13) |
| `RUN_END` | Logger, last row | detail: `reason=...`. DEV: `End Play in Editor` when PIE stops (`LEVEL_END` not seen yet). Harness runs (T37, `FinishRun`): `reason=complete\|timeout\|aborted`, with `;why=<text>` after `aborted`. `complete`: the scenario called `CompleteRun`; `timeout`: `RunTimeout` was reached; `aborted`: a run error (see `NOTE`), or the game was closed during the run (`why=Quit`). These are harness results: only the oracle says whether the AI behaved correctly |
| `PARAMS` | Controller on possess (T21) | npc_id, role, detail: the parameter values in use, as `key=value;...`; since T36 followed by `version=<name>` and the same flags as `RUN_START`; since T37 followed by `stream=<n>`, the seed of the NPC's own random stream: run seed x 1000 + role number (id starting with D 100, A 200, C 300, other 900) + the digits of the id, for example 101101 for D01 with seed 101; since 23 Dec 2026 the last key is `sight_rule=1`: the build has the rule "sight before attack" (`ai_spec.md` section 3) |
| `PERCEPTION` | Perception handler (T16, wired in T21) | npc_id, role, target_id, detail: `SIGHT_GAINED`, `SIGHT_LOST` or `HEARD;tag=...` |
| `NOTE` | Test keys, `BPC_AttackTokens` Begin Play (T28) and `CheckFallBackCondition` (T29: `fallback_due;...`, at most once per WaitCircle stay). T37, harness runs: `run_error;why=<code>`, written by the logger (`bad_version`) or the scenario controller (the other codes), with empty npc_id; codes below the table | npc_id, target_id (fall-back condition), detail |
| `EVENT_POSTED` | Arbiter `PostEvent` (T18) | event, priority, target_id (source), detail: `id=...;dist=...;<free text>` |
| `EVENT_ACCEPTED` | Arbiter (T18): the event becomes the active event | event, priority, target_id, detail: `id=...` |
| `EVENT_QUEUED` | Arbiter (T18): the event loses to the active event and waits. Since T31 also: the NPC is in a commitment window (Attack) and the event may not break it (`rule=commitment`). Since T32 also: the NPC is inside the minimum dwell time of its state (`rule=dwell`) | event, priority, target_id, detail: `id=...;behind=<active event>;rule=...` |
| `EVENT_EXPIRED` | Arbiter, staleness (T18): a queued event older than `T_stale` is dropped. Since the T35 fix also a queued ENEMY_SEEN whose source actor was destroyed (for example the replaced player), at any age | event, priority, target_id, detail: `id=...;age=...`, or `id=...;why=source_gone` (target_id `None`) |
| `EVENT_PREEMPTED` | Arbiter (T18): the active event is replaced and discarded | event (the old one), priority, target_id, detail: `id=...;by=<new event>;rule=...` |
| `EVENT_CLEARED` | Arbiter `ClearActiveEvent` and `ResetArbiter` (T18) | `ClearActiveEvent`: event, priority, target_id of the cleared event, detail: `id=...;reason=...`. `ResetArbiter`: event, priority and target_id empty, detail: `reset;reason=...;dropped=n` |
| `STATE_CHANGE` | `SetAIState` (T19) | npc_id, role, event and priority (the active event, if any), from_state, to_state, detail: `reason=<code>` (section 3.2) |
| `ILLEGAL_TRANSITION` | `SetAIState` (T19): the pair is not in `DT_AllowedTransitions`; state, timer and Blackboard stay unchanged | npc_id, role, event (the active event, if any), from_state, to_state, detail: `reason=<code>` (section 3.2) |
| `STATE_INIT` | `InitAIState` (T19), once per NPC on possess: the spawn state | npc_id, role, to_state, detail: `reason=init_patrol` or `reason=init_post`. from_state is empty (the spawn state has no "from"). Allies write it too: the DEV logs of 29 Nov 2026 have 4 rows per file (D01, D02, D03, A01) |
| `DAMAGE` | `BPC_Health.ReceiveDamage` (T24), once per damage taken | npc_id = the damaged actor (`Player` for the player), role = its `E_AIRole` (empty for the player), target_id = the damage causer, detail: `amount=...;health=...;max=...` (`health` after the damage, clamped at 0) |
| `DEATH` | `BPC_Health.ReceiveDamage` (T24), when health reaches 0 | Same columns as `DAMAGE`, detail: `reason=health_zero` |
| `TOKEN_GRANTED` | `BPC_AttackTokens.RequestToken` on the target (T28) | npc_id, role = the requester, target_id = the target (owner of the component), event empty, detail: `waited=<s>;lease=<s>;holders=n;max=n;leases=on\|off` |
| `TOKEN_DENIED` | `BPC_AttackTokens.RequestToken` (T28), only the first refusal of a waiting period (the NPC joins the queue) | npc_id, role = the requester, target_id = the target, detail: `ahead=n;holders=n;max=n;leases=on\|off` |
| `TOKEN_RELEASED` | `BPC_AttackTokens.ReleaseToken` (T28): end of a swing, interruption, the holder's death, or the target's death | npc_id, role = the holder, target_id = the target, detail: `reason=<code>;held=<s>;holders=n;max=n;leases=on\|off` |
| `TOKEN_EXPIRED` | `BPC_AttackTokens.PruneLeases` (T28), run at every request: a lease older than `T_lease`, or a holder that is gone | npc_id, role = the holder (empty if the actor was destroyed), target_id = the target, detail: `reason=lease\|holder_dead;age=<s>;holders=n;max=n;leases=on\|off` |
| `TOKEN_RENEWED` | `BPC_AttackTokens.RenewLease` (T28a), called by `BP_AIC_Base.RenewMyToken` at the start of every swing of a burst: the holder's lease starts again | npc_id, role = the holder, target_id = the target, detail: `reason=hit;hit=<n>;age=<s since last grant or renewal>;holders=n;max=n;leases=on\|off` |
| `ENGAGED` | `BPC_AttackTokens.SetEngaged` on the target (T28c), called from `BP_AIC_Base.MarkEngagedBy` when the player's hit damages a living NPC. Since T38 a hit by an attacker whose `GetNPCId` is `Player` counts too, so the stand-in's hits are player hits | npc_id = the engaged NPC, target_id = the target, detail: `reason=player_hit;until=<game s>;first=<game s>;prio=on\|off`. Every hit writes a row (a refresh keeps `first`) |
| `ENGAGE_END` | `BPC_AttackTokens.EndEngaged` (T28c), from `CheckEngaged` (run at every token request) or `SetEngaged` | npc_id = the NPC that stops being engaged, target_id = the target, detail: `reason=timeout\|max\|dead\|left_range\|replaced;held=<s>`. Because it is checked at the next request it can come a little after `until` |
| `ALARM_RAISED` | `BPC_AlarmCues.TryAlarm` (T30), when the NPC's group (`BP_DefenderGroup.ClaimAlarm`) accepts the claim: on a change to Chase whose reason starts with `enemy_`, or from test key C | npc_id, role = the raiser, target_id = the raiser's target (`Player`; empty for key C), event empty, detail: `group=<id>;why=enemy_seen\|test;loudness=<R_alarm / hearing range>;range=<R_alarm cm>;sound=yes\|no;dedupe=<s>`. The same moment the raiser reports a hearing noise with tag `Alarm` and range `R_alarm`. `sound=no` when the group has no horn or drum sound set. Logs of the first T30 build (before the dedupe fix of 5 Dec) have `cooldown=` instead of `dedupe=` |
| `SHOUT` | `BPC_AlarmCues.ShoutSpot` (T30), on the same change to Chase (and with key C) | npc_id, role = the shouter, target_id = its target, detail: `cue=spot;marker=!\|!!;sound=yes\|no`. `!!` = this NPC also raised the group alarm (an `ALARM_RAISED` row at the same time_s), `!` = the group alarm was already raised (inside `dedupe`) or the NPC has no group. `sound=no` when the NPC has no shout sound set |
| `QUEUE_POS` | `BP_AIC_Base.UpdateQueue` (attack queue), from `MeleeCheck` while in WaitCircle, only when the NPC's place changes | npc_id, role = the NPC, target_id = the target, detail: `pos=<n>;ready_slot=0\|1`; `pos` counts from 1 (1 = next to attack), `pos=0` = not in the queue (no request yet, or in `AttackCooldown`); `ready_slot=1` for places up to `ReadyCount` |
| `RECOVERY_START` | `BP_AIC_Base.RunRecovery` (T33), after an accepted HIT or STAGGERED that staggers the NPC, and on death | npc_id, role = the NPC, event = HIT, STAGGERED or DIED, target_id = who dealt the hit, detail: `action=<state>;move=yes\|no;hits=n;token=yes\|no;again=yes\|no`. Written after the token release and the state change it causes, at the same time_s |
| `RECOVERY_END` | `BP_AIC_Base.OnStaggerEnd` (T33), when `StaggerTime` is over, just before the event is cleared and the queue is evaluated. Not written on death | npc_id, role = the NPC, detail: `took=<s>;state=<state>` |
| `STUCK` | `BPC_StuckWatchdog` (T34), when the NPC made no progress towards its destination for `T_stuck` (checked every 0.25 s), and at stage 3 after a failed detour or when no detour point was found | npc_id, role = the NPC, target_id = the chase target (Chase only), detail: `stage=1\|2\|3;action=<a>;state=<state>;dist=<cm>;moved=<cm>;for=<s>`, plus `;alt=<cm>` on stage 2 and `;after=alt_none\|detour_failed` on a stage 3 that did not wait `T_stuck`. Actions: stage 1 `repath` (or `none` when `UseStuckRecovery` is off, then every row is stage 1), stage 2 `detour`, stage 3 `search` (Chase), `home` (Search, Investigate), `post_here` (Alert, Hold post), `skip_point` (Patrol). T34b: after the second `approach_failed` in a row the watchdog also writes `STUCK` in WaitCircle with `;src=approach_failed;fails=2` (on every row of that incident): stage 2 `detour` (point around the target), stage 3 `chase` (WaitCircle > Chase), or stage 1 `none` with recovery off. There `moved` and `for` count from the first of the two fails |
| `INVALID_TARGET` | `BPC_TargetWatchdog` (T35), checked every 0.25 s in Chase, WaitCircle and Attack, when the NPC's target is not a valid target (or has been unreachable for `T_unreach`); once per incident | npc_id, role = the NPC, target_id = the old target (its id from the last valid check if the actor is gone), detail: `why=dead\|gone\|not_enemy\|unreachable;state=<state>;inst=<object name>;action=posted\|none`, plus `;for=<s>` with `unreachable`. `posted`: TARGET_INVALID was posted to the NPC's own arbiter at the same time_s (watchdog on); `none`: watchdog off (`tgtwd=off`), nothing else happens |
| `RETARGET` | `BPC_TargetWatchdog.CloseIncident` (T35), only with the watchdog on, when an incident ends | npc_id, role = the NPC, target_id = the new target (`retarget` only), detail: `action=retarget\|search\|kept\|cleared;from=<old target id>;why=<why>;took=<s>;state=<state after>`. `retarget`: a new target was taken (same time_s as WaitCircle > Chase `retarget` when it came from WaitCircle); `search`: no other valid target, the NPC went to Search (`target_invalid`); `kept`: the target is valid or reachable again, or the NPC's target was changed by another path (for example the T20 sight re-target); `cleared`: the NPC left Chase, WaitCircle and Attack, or died. Written before the `EVENT_CLEARED` of the TARGET_INVALID event |
| `STUCK_END` | `BPC_StuckWatchdog` (T34), when an open stuck incident closes. Not written if no `STUCK` row opened one | npc_id, role = the NPC, detail: `reason=<r>;stages=<highest stage>;took=<s>;state=<state at the last STUCK>`, plus `;to=<state>` with `state_change`. Reasons: `reached` (the destination was reached), `new_goal` (the destination moved more than 1 m), `alt_reached` (the detour point was reached and taken as the destination), `fallback` (stage 3, same time_s as its `STUCK`), `state_change` (any state change, also death), `dead` (on death, before the state change) |
| `SCENARIO` | `BP_ScenarioController` (T37), harness runs only. First the setup row (`WriteSetup`), after `RUN_START` and before the first `PARAMS` row; then one mark per harness event (`MarkScenario`) | Setup row: npc_id empty, detail: `setup;map=<level>;seedset=<set>;seedidx=<n>;batch=<batch id>;run=<k>/<total>;timeout=<s>;subjects=<id>\|<id>;n=<zones>`, then `;spawn.<id>=x\|y\|z\|yaw` per NPC and `;t.<kind>=<s>` per scheduled event, and with a stand-in the T38 keys below. Mark: npc_id when the event is about one NPC, detail: `<kind>;planned=<s>[;<extra>]` |
| `PLAYER_ACTION` | `BP_AIC_StandIn` (T38), only in runs with the player stand-in | npc_id `Player`, role empty, detail: `act=<action>;kind=<kind>;phase=start\|swing\|end[;n=<k>][;result=<result>][;took=<s>];x=<cm>;y=<cm>`. target_id only on `swing` rows |

`SCENARIO` keys (T37):

| Key | Meaning |
|---|---|
| `seedset`, `seedidx` | `Eval`, `Pilot`, or `Manual` when the command line gives no `SeedSet`; `seedidx` is the seed's index in that set (`DT_Seeds`) |
| `batch`, `run` | Batch id and place in the batch; `batch` is empty in a run started by hand |
| `timeout` | `RunTimeout` of the scenario's row in `DT_Scenarios` |
| `subjects`, `n` | Ids of the NPCs that are scored (zones with `IsSubject`); number of spawn zones |
| `spawn.<id>` | Drawn spawn place: the point on the floor (NavMesh) in whole cm and the yaw in whole degrees. The NPC stands half its capsule height above it |
| `t.<kind>` | Drawn time of a scheduled event, 2 decimals, in seconds from `BeginScenario` (the time of the setup row), not from the start of the level. T38: for an event with `After`, the drawn time is added to the drawn time of that earlier event (before rounding); `t.<kind>` is the sum |
| `planned` | On a mark: the event's `t.<kind>`; empty when the kind is not in the schedule |
| `standin` | `yes` when the scripted player stand-in plays the run (T38). The other T38 keys are written only then |
| `route` | Number of the drawn route, from 1 (its place in `StandInRoutes`) |
| `p.start`, `p.show`, `p.hide` | Drawn start place and drawn end points of the show and hide legs, `x\|y` in whole cm |
| `invuln` | `yes` or `no`: the stand-in takes no damage until its `Die` action |

`PLAYER_ACTION` keys (T38). When a scheduled event fires, the stand-in first ends a running action, then writes the `SCENARIO` mark, then the `start` row, and only then begins to act. The mark is therefore the start of the action, not its result.

| Key | Meaning |
|---|---|
| `act` | `Move`, `Stop`, `Attack` or `Die` (`E_StandInAction`) |
| `kind` | The scheduled event that started the action |
| `phase` | `start`, `swing` (one per punch, `Attack` only) or `end` |
| `n` | On `swing`: number of the swing in this action, from 1 |
| `result` | On `end`. `reached`: the last point was reached. `done`: finished (all swings used, stopped, or dead by its own `Die`). `failed`: a move or an approach did not succeed (no path, or 10 s passed). `interrupted`: the next event started. `target_dead`: the target of the attack died. `no_target`: no living enemy. `dead`: the stand-in died during the action, or was already dead when the event fired |
| `took` | On `end`: seconds since the `start` row |
| `x`, `y` | Place of the stand-in in whole cm |

`run_error` codes (T37). Each is followed by `RUN_END reason=aborted;why=<same text>`, and no setup row is written.

| Code | Meaning |
|---|---|
| `bad_version` | `Version` in the run options is not `Baseline`, `Naive` or `Full` |
| `scenario_mismatch` | `Scenario` in the run options is not the `ScenarioRow` of the map's controller |
| `seed_zero` | Harness run with seed 0 or without a seed |
| `no_scenario_row`, `no_timeout` | No row in `DT_Scenarios` for this scenario, or its `RunTimeout` is 0 (not set) |
| `zone_no_npc;zone=<i>` | Spawn zone number `<i>` (from 0) has no NPC set |
| `zone_no_nav;zone=<i>` | Spawn zone number `<i>` found no NavMesh point in 5 tries |
| `bad_schedule` | T38: `After` names an event that is not earlier in the schedule list |
| `standin_no_route` | T38: no route is set, or the drawn route has no leg `start`, `show` or `hide` with at least one point |
| `standin_no_nav` | T38: a drawn start or end point found no NavMesh point in 5 tries |
| `standin_spawn_failed`, `standin_no_controller` | T38: the stand-in or its AI controller could not be created |

Seen in logs so far: `bad_version`, `scenario_mismatch` and `seed_zero`. The other four T37 codes are built but not tested yet. T38, tested on purpose in DEV runs on 23 Dec 2026: `bad_schedule`, `standin_no_route` (no route set) and `standin_no_nav`; the last two codes of the table are not tested.

The test dummy (`BP_TestDummy`, role `TestDummy`, no AI controller) has a `BPC_Health` and writes `DAMAGE` and `DEATH` rows, but no `PARAMS` or `STATE_INIT` rows, and no state rows.

Later tasks add records (for example watchdog and stuck records in T34 and T35). New enumerators go at the **end** of `E_LogRecord`, and each gets a row in this table and in `RECORDS` in `check_ailog.py`.

T18 issue #100 names `PREEMPTED`; this format uses `EVENT_PREEMPTED` so all arbiter records start with `EVENT_`.

### 3.1 Arbiter detail keys (T18)

Taken from the DEV logs of 26 Nov 2026 (`Saved/AILogs/DEV_Full_seed0_20261126-170443.csv`, `-170515`, `-170534`, `-172502`). Each NPC has its own arbiter, so `id` counts per NPC.

| Key | On records | Meaning |
|---|---|---|
| `id` | all `EVENT_*` except a reset | Number of the event in this NPC's arbiter, given when it is posted. Links the POSTED row to its later ACCEPTED, QUEUED, PREEMPTED, EXPIRED or CLEARED row |
| `dist` | `EVENT_POSTED` | Distance in cm from the NPC to the source location. `0.0` when the event has no source (for example ALARM, PERIODIC from the test keys) |
| `rule=latest` | `EVENT_PREEMPTED` | T36, arbiter off (`arb=off`): the new event replaced the active one at once, without priority order; `by=` is the new event type. The new event is then `EVENT_ACCEPTED` |
| `age` | `EVENT_EXPIRED` | Seconds since the event was posted. Staleness is checked every 0.25 s, so `age` can be up to about 0.25 s above `T_stale` |
| `by` | `EVENT_PREEMPTED` | Event type of the new event that replaced this one |
| `behind` | `EVENT_QUEUED` | Event type of the active event this one lost to. With `rule=commitment` (T31) it is the active event at that moment, or `None` when there is none (for example after a hit was cleared as `committed`) |
| `rule` | `EVENT_PREEMPTED`, `EVENT_QUEUED` | Which rule decided: `priority` (lower number wins), `recent` (same priority, posted in a later frame wins), `nearest` (same priority and frame, smaller `dist` wins), `order` (same priority, frame and distance, posted first wins). `order` has not appeared in a log yet. `commitment` (`EVENT_QUEUED` only, T31): the NPC is in Attack and `CanBreakCommitment` of the event is false in `DT_EventPriority`, so it waits whatever its priority. `dwell` (`EVENT_QUEUED` only, T32): less than `T_dwell` has passed since the NPC's last `STATE_CHANGE`, and the event's priority is equal to or lower than that of the state |
| `reason` | `EVENT_CLEARED` | Why the event was cleared or the arbiter reset (for example `test_U`, `test_Y` from the test keys) |
| `reset` | `EVENT_CLEARED` | Flag (no value): the row comes from `ResetArbiter`, not `ClearActiveEvent` |
| `dropped` | `EVENT_CLEARED` (reset) | Number of queued events dropped by the reset |
| `tag` | `EVENT_POSTED`, `PERCEPTION` | Noise tag of a hearing stimulus, for example `tag=Noise` |
| `amount` | `EVENT_POSTED` HIT, STAGGERED (T27) | Damage of the non-lethal hit that posted the event, for example `amount=25.0` |
| `holders` | all `TOKEN_*` (T28) | Number of tokens out on this target **after** the row's change |
| `max` | all `TOKEN_*`, `NOTE` `tokens_ready` (T28) | Tokens per target (`MaxAttackers` of the `DT_AIParams` row the target's component reads, `ParamsRole`, default `Defender`) |
| `leases` | all `TOKEN_*`, `NOTE` `tokens_ready` (T28) | `on` or `off`: the component's `UseLeases` switch (off = no lease expiry, no dead-holder pruning, no release on the holder's death; for the naive version, T36) |
| `lease` | `TOKEN_GRANTED`, `NOTE` `tokens_ready` (T28) | `T_lease` in seconds used by this target |
| `waited` | `TOKEN_GRANTED` (T28) | Seconds the NPC waited in the queue; `0.0` if it got the token on its first request |
| `ahead` | `TOKEN_DENIED` (T28) | The NPC's place in the queue when it joined it (number of NPCs waiting ahead of it) |
| `held` | `TOKEN_RELEASED` (T28) | Seconds the token was held |
| `age` | `TOKEN_EXPIRED` (T28) | Seconds since the grant. Leases are checked only when someone requests a token on that target, so `age` can be above `T_lease` |
| `reason` | `TOKEN_RELEASED`, `TOKEN_EXPIRED` (T28) | See section 3.2 |
| `dist` | `STATE_CHANGE` > Attack, > WaitCircle from Chase, WaitCircle > Chase (T29) | Distance in cm from the NPC to its target when `MeleeCheck` decided (not the arbiter `dist` above, which is to the event source) |
| `moves` | `STATE_CHANGE` leaving WaitCircle (T29) | Circle moves (`BTT_NextCirclePoint` successes) made in this WaitCircle stay; `0` when the NPC left before its first move |
| `settles`, `shuffles` | `STATE_CHANGE` leaving WaitCircle (T29a) | Settles and side steps in this WaitCircle stay; `moves` = settles + shuffles |
| `prefr`, `bear` | `STATE_CHANGE` leaving WaitCircle (T29b) | The NPC's preferred radius (cm) and preferred side (degrees from where the target faces) in this stay |
| `hits`, `burst`, `end`, `extra` | `STATE_CHANGE` Attack > WaitCircle and `TOKEN_RELEASED` `attack_done`/`attack_interrupted` (T28a, T28c) | Swings started in the last burst, its planned length, why it ended (`done`, `target_out`, `target_dead`, `token_lost`, `state_left`, `interrupted`, and since T35 `target_gone`: the target actor no longer exists) and how many extra bursts the engaged NPC made. After an extra burst `hits` and `burst` describe that last burst only |
| `hit`, `age` | `TOKEN_RENEWED` (T28b) | Swing number in the burst (`0` for an `engaged_extra` renewal) and seconds since the last grant or renewal |
| `prio` | `TOKEN_GRANTED` (T28c) | `engaged` when the grant went to the engaged NPC at the front of the queue, else `queue` |
| `until`, `first` | `ENGAGED` (T28c) | Game time when the engagement ends unless refreshed, and game time of the first hit of this engagement |
| `held` | `ENGAGE_END` (T28c) | Seconds from the first hit to the end of the engagement |
| `pos`, `ready_slot` | `QUEUE_POS` (attack queue) | See section 3 |
| `group`, `why`, `loudness`, `range`, `sound`, `dedupe` | `ALARM_RAISED` (T30) | Group id (for example `G1`); `enemy_seen` (a spotting) or `test` (key C); noise loudness and range of the alarm noise; whether a horn or drum sound was played; `AlarmDedupe` of the group in seconds (no other raise for the group within this time) |
| `cue`, `marker`, `sound` | `SHOUT` (T30) | `cue=spot` (the only cue so far); the marker shown over the NPC (`!` or `!!`); whether a shout sound was played |
| `goal` | `EVENT_POSTED` ALARM (T30) | `goal=target`: the event location is the raiser's target position at the alarm moment (the player's last seen position), not the raiser's position |
| `why`, `ratio`, `K`, `enemies`, `allies`, `health`, `H_low` | `NOTE` `fallback_due` (T29) | Fall-back condition: `why=outnumbered` (enemy-to-ally ratio within `EngageRadius` above `K`; the NPC itself counts as an ally) or `why=low_health` (health fraction below `H_low`). Logged only; the Fall back state comes in T51 |
| `action`, `move`, `hits`, `token`, `again` | `RECOVERY_START` (T33) | What was interrupted: the NPC's state, whether it was moving on a path, the swings started in this attack (0 = still walking in), whether it held a token, and whether it was already recovering (`again=yes` restarts `StaggerTime`) |
| `took`, `state` | `RECOVERY_END` (T33) | Recovery time in s since the first `RECOVERY_START` of this recovery (`again=no`), and the NPC's state at the end |
| `stage`, `action`, `dist`, `moved`, `for`, `alt`, `after` | `STUCK` (T34) | Stage 1 to 3 and what was done (section 3); distance to the destination in cm; distance moved since the check window started; seconds since the window started; distance of the detour point from the destination; why stage 3 came early |
| `src`, `fails` | `STUCK` (T34b) | `approach_failed`: the incident came from blocked walk-ins, not from a move; how many fails in a row opened it |
| `reason`, `stages`, `took`, `state`, `to` | `STUCK_END` (T34) | Why the incident closed (section 3); the highest stage reached; seconds since its first `STUCK` row; the state at its last `STUCK`; the new state with `state_change` |
| `why`, `state`, `inst`, `action`, `for` | `INVALID_TARGET` (T35) | Why the target is invalid; the NPC's state; the old target's object name (to tell a replaced player from the new one, both have id `Player`); `posted` or `none` (section 3); with `unreachable`, seconds the target has been unreachable |
| `action`, `from`, `why`, `took`, `state` | `RETARGET` (T35) | How the incident ended (section 3); the old target's id; the `why` of its `INVALID_TARGET`; seconds since the `INVALID_TARGET`; the NPC's state after |
| `why`, `tgt` | `EVENT_POSTED` TARGET_INVALID (T35) | The `why` of the incident; the old target's id (`tgt`, since the T35 fix). Source = the old target if it still exists; if it was destroyed (`why=gone`) the source and target_id are empty (before the T35 fix: the NPC itself) |
| `why` | `EVENT_EXPIRED` (T35 fix) | `source_gone`: the event's source was destroyed while it was queued |

Free text without `=` may follow the keys on `EVENT_POSTED` to say where the event came from: `sight` (perception), `from_damage` (ATTACKED posted on a non-lethal hit, T27), `health_zero` (DIED posted on death, T27), `test`, `test far`, `test near`, `test later`, `test far again` (test keys in `Lvl_Core_Test`). Since T30: `heard;tag=Alarm` (ALARM from hearing the group alarm, location = the raiser), `heard;tag=Alarm;goal=target` (location = the raiser's target), `self;why=test` (ALARM posted to D02 itself by key C), `ally_spotted;by=<id>` (ENEMY_SEEN for the raiser's target, posted to an NPC that heard the alarm while in Search; the NPC did not see the target itself), `ally_died` (ALLY_DIED posted on a death, source = the dead NPC). Since T31: `test_M` (ALARM and ENEMY_SEEN posted by key M in `Lvl_Core_Test` to every NPC that is in Attack, source = the player). Since T32: `test_R1` to `test_R4` (NOISE, NOISE, ALARM, ALARM posted by key R to D02, source = the player). Scripts should not rely on this text, except `check_ailog.py`, which reads `ally_spotted` (section 3.8).

On `EVENT_POSTED` ENEMY_IN_MELEE (T27) the detail shows `dist=` twice: once from the arbiter (distance to the source) and once from `MeleeCheck` (distance to the target). Both are distances in cm; scripts should read the first.

Since T19 (29 Nov 2026), `PostEvent` decides "accepted" with an `IsPending(Id)` check: the new event counts as accepted when it is no longer in the queue after evaluation. Before this fix, an event that was accepted and cleared in the same evaluation (for example ALLY_DIED out of range) also got an `EVENT_QUEUED` row behind itself (seen in `Saved/AILogs/DEV_Full_seed0_20261129-151314.csv`, `behind=ALLY_DIED;rule=order`). DEV logs written before the fix can contain such rows; that `rule=order` row is not a real tie.

### 3.2 State reason codes (T19)

The `reason=` value on `STATE_INIT`, `STATE_CHANGE`, `ILLEGAL_TRANSITION` and on the `EVENT_CLEARED` rows written by the states. "Seen" means the code appears in the DEV logs of 29 Nov 2026 (`Saved/AILogs/DEV_Full_seed0_20261129-*.csv`).

| Code | On record | Meaning | Seen |
|---|---|---|---|
| `init_patrol` | `STATE_INIT` | Spawn state Patrol (the NPC has a patrol route) | yes |
| `init_post` | `STATE_INIT` | Spawn state Hold post (no route; the placement location and rotation are the post) | yes |
| `noise` | `STATE_CHANGE` | Patrol or Hold post > Investigate on a NOISE event | yes |
| `ALARM`, `ALLY_DIED` | `STATE_CHANGE` | > Alert on a group event within `R_alarm`; the code is the event name | yes (both by 5 Dec) |
| `investigate_timeout` | `STATE_CHANGE` | Investigate > home state (Patrol or Hold post) after `T_investigate` | yes |
| `position_reached` | `STATE_CHANGE` | Alert > Hold post on arrival; the arrival point becomes the new post. Since T30 only a fall-back, when Alert > Search is refused | yes (before T30) |
| `spot_reached` | `STATE_CHANGE` | Alert > Search on arrival at the alarm or ally-death spot (T30 look-around); the search centre is the NPC's own location, and the NPC keeps its post or route | yes (5 Dec) |
| `test_illegal` | `ILLEGAL_TRANSITION` | Forced illegal change from test key H (Patrol or Hold post > Attack) | yes |
| `investigate_done` | `EVENT_CLEARED` | The NOISE is cleared after Investigate ended | yes |
| `alert_done` | `EVENT_CLEARED` | The ALARM or ALLY_DIED is cleared after Alert > Hold post (since T30 only in the fall-back; normally the event is cleared with `search_done`) | yes |
| `out_of_range` | `EVENT_CLEARED` | Group event farther than `R_alarm`; no state change | yes |
| `engaged` | `EVENT_CLEARED` | Group event while the NPC is engaged with a valid target (priority 4 rule); no state change | not yet |
| `enemy_in_sight` | `EVENT_CLEARED` | NOISE while the NPC has sight of an enemy; no state change | not yet |
| `test_U` | `EVENT_CLEARED` | Test key U (from T18, section 3.1) | yes |
| `health_zero;by=<id>` | `STATE_CHANGE` | Any state > Dead when health reaches 0 (T24). `by` is the `GetNPCId` of the damage causer. Since T27 the row has event DIED | yes |
| `dead` | `EVENT_CLEARED` | `ResetArbiter` on death (T24): detail `reset;reason=dead;dropped=n`. Since T27 this also clears the DIED event | yes |
| `health_zero` | `DEATH` | Health reached 0 (T24) | yes |
| `enemy_seen;target=<id>` | `STATE_CHANGE` | Patrol, Hold post, Investigate or Alert > Chase on ENEMY_SEEN (T20) | yes |
| `enemy_resighted;target=<id>` | `STATE_CHANGE` | Search > Chase when the enemy is seen again (T20) | yes |
| `sight_lost;lost_s=<s>` | `STATE_CHANGE` | Chase > Search after `T_lose` without sight (T20). Also used after `attacked;by=` when the NPC never saw the attacker (T27) | yes |
| `search_timeout` | `STATE_CHANGE` | Search > home state after `T_search` (T20). Since T30 after `T_search` plus a random 0 to 2 s, both after a lost target and after the look-around; since T37 the random part is drawn from the NPC's seeded stream (`PARAMS` `stream`) | yes |
| `search_done` | `EVENT_CLEARED` | The ENEMY_SEEN of the chase is cleared when Search ends (T20); since T30 also the ALARM or ALLY_DIED of a look-around | yes |
| `retarget` | `EVENT_POSTED` (free text) | ENEMY_SEEN posted by `CheckTargetSight` for another enemy in sight when the target is lost (T20) | not yet |
| `enemy_in_melee;target=<id>` | `STATE_CHANGE` | Chase > Attack on ENEMY_IN_MELEE (T27) | yes |
| `attack_done` | `STATE_CHANGE` | Attack > WaitCircle after a finished swing (T27) | yes |
| `attack_interrupted` | `STATE_CHANGE` | Attack > WaitCircle when the attack was interrupted by a hit (event column STAGGERED) (T27). Since T33 only by a stagger hit, also during the walk-in | yes (T33: 8 Dec) |
| `cooldown_done;target=<id>` | `STATE_CHANGE` | WaitCircle > Attack after `AttackCooldown`, target still in `AttackRange` (T27). **Replaced by `token_granted;target=<id>` in T28**; only in logs before 1 Dec 2026 T28 | yes (before T28) |
| `token_granted;target=<id>` | `STATE_CHANGE` | Chase > Attack or WaitCircle > Attack right after a `TOKEN_GRANTED` (T28; replaces `enemy_in_melee;target=` and `cooldown_done;target=`). Since T29: `token_granted;target=<id>;dist=<cm>` from Chase (decided at `EngageRadius`), plus `;moves=n` from WaitCircle | yes |
| `no_token;target=<id>` | `STATE_CHANGE` | Chase > WaitCircle: the token was refused; the NPC waits in the queue (T28, at `AttackRange`). Since T29 decided at `EngageRadius`, with `;dist=<cm>` | yes |
| `cooldown;target=<id>;dist=<cm>` | `STATE_CHANGE` | Chase > WaitCircle within `EngageRadius` while `AttackCooldown` is still running (the NPC just swung and came back from Chase); no token request (T29) | not yet |
| `approach_failed` | `STATE_CHANGE`, `TOKEN_RELEASED` | `BTT_AttackAbort`: the walk in to the target failed or ran out of the Time Limit (2.0 s in logs up to `DEV_Full_seed0_20261202-174458`, 3.0 s after); the token is released, then Attack > WaitCircle, and `AttackCooldown` starts (T29) | yes |
| `fallback_due;why=outnumbered\|low_health;...` | `NOTE` | Fall-back condition met while in WaitCircle (T29, keys in 3.1); no state change | not yet |
| `waiting_token` | `EVENT_CLEARED` | ENEMY_IN_MELEE cleared after Chase > WaitCircle `no_token` (T28) | not yet |
| `state_refused` | `TOKEN_RELEASED` | Token released because `SetAIState` refused the change to Attack (T28) | not yet |
| `attack_done`, `attack_interrupted` | `TOKEN_RELEASED` | Token released in `OnAttackDone`, just before Attack > WaitCircle (T28) | `attack_done` yes |
| `dead` | `TOKEN_RELEASED` | The holder died (`HandleDeath` > `HolderDied`), only with `leases=on` (T28) | not yet |
| `target_dead` | `TOKEN_RELEASED`, `STATE_CHANGE` | The target died: its component releases every token and empties the queue (T28). Since the T35 fix also Attack > WaitCircle (and its `TOKEN_RELEASED`, if the token was still held) when the target watchdog ends the walk-in to a dead target; and burst `end=target_dead` when a swing would start on a dead target (every version) | yes |
| `target_gone` | `TOKEN_RELEASED`, `STATE_CHANGE`, `ENGAGE_END` | The target actor was destroyed (End Play, reason Destroyed; for example key 1 replaces the player): its component releases every token, empties the queue and (since the T35 fix) ends its engagement (`ENGAGE_END`). In every version (T35). Since the T35 fix also Attack > WaitCircle from the target watchdog during the walk-in | yes (13 Dec) |
| `target_unreachable` | `STATE_CHANGE`, `TOKEN_RELEASED` | T35 fix, watchdog on: Attack > WaitCircle (token released, `AttackCooldown` starts) because the target became unreachable during the walk-in. Not counted as a blocked walk-in by the stuck watchdog (only `approach_failed` is). While the target stays unreachable the NPC asks for no token | not yet |
| `target_invalid` | `TOKEN_RELEASED` | The NPC handed back its token because its target became invalid (T35, re-target or search) | not yet |
| `retarget;target=<id>;from=<id>;why=<why>` | `STATE_CHANGE` | WaitCircle > Chase: the target watchdog took a new target (T35). Same time_s as `RETARGET action=retarget` | yes (13 Dec) |
| `target_invalid;why=<why>` | `STATE_CHANGE`, `EVENT_CLEARED` | Chase or WaitCircle > Search (Chase as fall back): the target is invalid and no other valid target is seen (T35); the TARGET_INVALID event is then cleared `target_invalid`. Same time_s as `RETARGET action=search` | yes (13 Dec) |
| `retargeted` | `EVENT_CLEARED` | TARGET_INVALID cleared after a new target was taken (T35) | yes (13 Dec) |
| `no_target`, `target_valid` | `EVENT_CLEARED` | TARGET_INVALID cleared without action: the NPC is no longer in Chase, WaitCircle or Attack, or the old target is valid again (T35) | not yet |
| `committed` (TARGET_INVALID) | `EVENT_CLEARED` | TARGET_INVALID in Attack: not handled during the swing; the watchdog posts it again after the attack (T35) | not yet |
| `ignored_invalid;why=<why>` | `NOTE`, `EVENT_CLEARED` | Target watchdog on (T35): a sighting of an actor that is not a valid target (dead, not an enemy, or dropped as unreachable and still unreachable) is ignored, one `NOTE` per actor; an ENEMY_SEEN whose source is no longer valid is cleared `ignored_invalid` | yes (13 Dec) |
| `lease` | `TOKEN_EXPIRED` | The holder kept the token longer than `T_lease` (T28) | yes |
| `holder_dead` | `TOKEN_EXPIRED` | The holder is invalid or dead at the next request; backup for a holder that did not go through `HandleDeath` (T28) | not yet |
| `tokens_ready;lease=<s>;holders=0;max=n;leases=on\|off;engprio=on\|off` | `NOTE` | `BPC_AttackTokens` Begin Play, one row per actor with the component (T28; `engprio` = `UseEngagePriority` since T36) | yes |
| `recovery_off;cause=<event>` | `NOTE` | T36, recovery off (`recov=off`): an interrupt (HIT, STAGGERED or DIED) that would start a recovery; target_id = the causer. On DIED the NPC still stops moving, its montage and its weapon trace | yes |
| `baseline_stub;tree=BT_Defender` | `NOTE` | T36, `scripted=on` but `BaselineTree` is not set: the NPC runs the decision tree. Baseline stub until T53 | yes |
| `version_error;version=<name>` | `NOTE` | T36, `StartRun`: no `DT_AIVersions` row for the chosen version; the run uses every layer on | not yet |
| `test_Z;leases=on\|off` | `NOTE` | Test key Z in `Lvl_Core_Test`: toggles `UseLeases` on the player's component (T28) | not yet |
| `target_left_range` | `STATE_CHANGE` | WaitCircle > Chase when the target is out of `AttackRange` (T27). Since T29 the limit is `EngageRadius` and the code is `target_left_range;dist=<cm>;moves=n`; the NPC keeps its place in the token queue. Also logged after the target died (with a small `dist`) in logs before T35; since T35 the target watchdog handles a dead target (`retarget` or `target_invalid`); since the T35 fix, with the watchdog on, never for a dead or gone target | yes |
| `sight_blocked;target=<id>;dist=<cm>` | `STATE_CHANGE` | WaitCircle > Chase when the NPC has not seen its target for `T_dwell` (23 Dec 2026), followed by the same movement keys as `target_left_range` (`moves=` and the rest); the NPC keeps its place in the token queue. `T_lose` counts from the loss of sight | yes |
| `attacked;by=<id>` | `STATE_CHANGE` | Patrol, Hold post, Investigate, Alert or Search > Chase on ATTACKED (T27) | yes |
| `attack_started` | `EVENT_CLEARED` | ENEMY_IN_MELEE cleared after Chase > Attack (T27) | yes |
| `no_attack` | `EVENT_CLEARED` | ENEMY_IN_MELEE cleared without an attack (`CanAttack` false) (T27) | yes |
| `stagger_end` | `EVENT_CLEARED` | HIT or STAGGERED cleared when `StaggerTime` ends (T27) | yes |
| `engaged` (ATTACKED) | `EVENT_CLEARED` | ATTACKED while the NPC is in Chase, WaitCircle or Attack; no state change (T27; re-targeting is T35) | yes |
| `attacked_done` | `EVENT_CLEARED` | ATTACKED cleared after > Chase (T27) | yes |
| `ignored` | `EVENT_CLEARED` | ATTACKED in a state that does not react to it (T27) | not yet |
| `committed` | `EVENT_CLEARED` | HIT on an NPC in Attack, cleared at once: no stagger, no release (T31, done early) | yes (3 Dec) |
| `hit`, `engaged_extra` | `TOKEN_RENEWED` | Lease renewed at the start of a swing, or for the engaged NPC's extra burst (T28b, T28c) | yes (3 Dec) |
| `player_hit` | `ENGAGED` | A player hit made the NPC the engaged one (T28c) | yes (3 Dec) |
| `timeout`, `max`, `dead`, `left_range`, `replaced`, `target_gone` | `ENGAGE_END` | Engagement ended: `EngageTime` passed, `EngageMax` reached, the NPC died, it is beyond `EngageRadius`, the player hit another NPC (T28c), or the player pawn was destroyed (T35 fix, End Play Destroyed) | `timeout`, `replaced` yes (3 Dec) |
| `stuck_fallback` | `STATE_CHANGE` | Stuck watchdog stage 3 (T34): Chase > Search at the last known location, Search or Investigate > home state, Alert > Hold post with the post at the current spot, WaitCircle > Chase after a blocked walk-in (T34b). Same time_s as `STUCK stage=3` | yes (9 Dec, Chase > Search; 12 Dec, WaitCircle > Chase) |
| `engage_unblocked` | `NOTE` | Stuck watchdog (T34b): after a blocked walk-in the NPC is now at least `StuckMinProgress` closer to the target than at the takeover, so it may ask for a token again | yes (12 Dec) |
| `stuck_goal_kept` | `NOTE` | Stuck watchdog (T34 fix, 12 Dec): the destination changed less than `T_stuck` after the watchdog's own stage 1 or 2 (for example Patrol picking its next point after the repath); the incident stays open and the next `STUCK` goes on to the next stage | yes (12 Dec) |
| `detour_reached` | `NOTE` | Stuck watchdog (T34): the detour point was reached but the state does not take it as its destination (Chase, Hold post); the watch starts again | not yet |

Since T30, `BPC_AlarmCues.PostAllyDied` posts ALLY_DIED (free text `ally_died`) to every living NPC of the same faction when an NPC changes to Dead (not for faction `Civilian` or `None`); each receiver filters it by `R_alarm` on arrival. The log has no faction column, so `check_ailog.py` uses role as the faction.

A state clears its event only after its state change, so `EVENT_CLEARED` follows the `STATE_CHANGE` row. Events the states do not handle yet stay active and get one `NOTE` row with detail `unhandled` (`unhandled_in_T19` in logs before T20, for example `DEV_Full_seed0_20261129-152048.csv`). Since T27, ENEMY_SEEN, ENEMY_IN_MELEE, HIT, STAGGERED, ATTACKED and DIED are all handled.

Death since T27 (plan step 16): `DEATH`, then at the same time_s `EVENT_POSTED` DIED (`health_zero`), `EVENT_PREEMPTED` of the active event if there was one (`by=DIED`), `EVENT_ACCEPTED` DIED, since T33 `RECOVERY_START` with event DIED, `STATE_CHANGE` X > Dead with event DIED and `health_zero;by=<id>`, and `EVENT_CLEARED` `reset;reason=dead;dropped=n` (seen in `DEV_Full_seed0_20261201-174142.csv`). A lethal hit posts no HIT, STAGGERED or ATTACKED.

### 3.3 Damage and death checks in `check_ailog.py` (T24)

T35 fix: when a target id comes back as a new actor (`INVALID_TARGET why=gone`, `TOKEN_RELEASED` or `ENGAGE_END` `reason=target_gone`), its health and death state are reset, so the replaced player starts at full health.

As implemented in `tools/scoring/check_ailog.py`. Checked per `npc_id`. "Same time_s" means within `--tol` (default 0.001 s).

| Rule | Result if broken |
|---|---|
| `DAMAGE` and `DEATH` have an npc_id | error |
| `DAMAGE` detail has numeric `amount`, `health` and `max` | error |
| `health` = previous `DAMAGE` row's `health` for this npc_id (or `max` for its first `DAMAGE` row) minus `amount`, clamped at 0; tolerance 0.01 | error |
| No `DAMAGE` row after the npc_id's `DEATH` | error |
| At most one `DEATH` per npc_id (a damaged NPC need not die) | error |
| `DEATH` has a `DAMAGE` row for this npc_id before it, and the last one has `health` 0 (0.01 tolerance) | error |
| `DEATH` at the same time_s as that last `DAMAGE` row | warning |
| `PERCEPTION` row for the npc_id after its `DEATH` | warning |
| NPC with a `STATE_INIT` before its `DEATH`: its next state row (`STATE_CHANGE` or `ILLEGAL_TRANSITION`) is `STATE_CHANGE` > Dead at the same time_s as `DEATH` | error |
| No state row after that `STATE_CHANGE` > Dead | error |
| NPC with a `STATE_INIT` that has a `DEATH` but never gets `STATE_CHANGE` > Dead after it | error (at end of file) |

Order matters: `STATE_CHANGE` > Dead must come after the `DEATH` row (higher `seq`). The `STATE_CHANGE` > Dead row also goes through the T19 checks (the pair must be a row of `DT_AllowedTransitions`). Actors without `STATE_INIT` (the player, the test dummy) get only the `DAMAGE` and `DEATH` checks. The script does not check `role`, `target_id` or the `reason` value on `DAMAGE` and `DEATH` rows, apart from the general check that a non-empty role is a known `E_AIRole` name.

### 3.4 Attack, hit and death checks in `check_ailog.py` (T27)

As implemented in `tools/scoring/check_ailog.py`. `AttackCooldown` and `StaggerTime` are read from the NPC's `PARAMS` row, never typed in the script.

| Rule | Result if broken |
|---|---|
| A `STATE_CHANGE` > Attack never has event HIT or STAGGERED | error |
| A `STATE_CHANGE` > Attack comes at least `StaggerTime` after the NPC's last `EVENT_ACCEPTED` HIT or STAGGERED | error |
| Each WaitCircle > Attack comes at least `AttackCooldown` after the NPC's last Attack > WaitCircle | error |
| Dead NPCs never attack: no `DAMAGE` row whose target_id (the causer) is an NPC with a `DEATH` row | error |
| No `EVENT_POSTED` HIT, STAGGERED or ATTACKED for an NPC after its health 0 `DAMAGE` row | error |
| NPC with a `STATE_INIT`: `DEATH` is followed at the same time_s by `EVENT_POSTED` DIED, and its `STATE_CHANGE` > Dead has event DIED | error in a file with at least one `EVENT_POSTED` DIED, warning in older files (T24 direct death path) |
| Chase > Search after `attacked;by=` without any SIGHT_GAINED: `T_lose` is measured from that `STATE_CHANGE` > Chase (or a later SIGHT_LOST), not required to follow a SIGHT_LOST | error if less than `T_lose` |

The T27 plan's warning "DAMAGE for Player after the player's DEATH" is covered, more strictly, by the T24 error "No `DAMAGE` row after DEATH" (section 3.3).

### 3.5 Attack-token checks in `check_ailog.py` (T28)

As implemented in `tools/scoring/check_ailog.py` since T29 Sitting 1 (2 Dec 2026; before that the T28 version was only proposed). `max` and `lease` are read from the rows' own detail, never typed in the script. The rules apply only to files with at least one `TOKEN_*` row, so logs from before T28 still pass.

| Rule | Result if broken |
|---|---|
| `TOKEN_*` rows have a target_id; detail has numeric `holders` and `max`, and `leases=on\|off` | error |
| npc_id empty only on `TOKEN_EXPIRED` `reason=holder_dead` | error |
| Holder count per target, rebuilt from GRANTED (+1) and RELEASED/EXPIRED (−1): never above `max`, always equal to the row's `holders` | error |
| No GRANTED to an NPC that already holds on that target; no RELEASED/EXPIRED for an NPC that does not hold | error |
| Every `STATE_CHANGE` > Attack: the NPC holds a token at that row | error |
| An NPC still in Attack after its token was taken away (`lease`) | warning (stuck swing; T33/T34) |
| The same with reason `target_dead` or `target_gone` (the swing in progress may finish; T35 fix) | INFO only |
| Attack > WaitCircle `target_dead`, `target_gone` or `target_unreachable` (T35 fix) is accepted like `attack_done` | - |
| Every Attack > WaitCircle comes right after (same time_s) a `TOKEN_RELEASED` for that NPC with `attack_done` or `attack_interrupted`, unless its token was already taken away during the swing | error |
| With `leases=on`: an NPC's `DEATH` while holding a token is followed at the same time_s by `TOKEN_RELEASED` `reason=dead` | error |
| No `TOKEN_*` row for an NPC after its `DEATH` (except that release, and with `leases=off` a `TOKEN_RELEASED` `target_gone` or `target_dead`: a dead holder keeps its token until the target goes or dies, T36); no `TOKEN_GRANTED` for a target after the target's `DEATH` | error |
| Stale tokens (SC4 "0 stale tokens"): with `leases=on`, a `TOKEN_DENIED` on a target while one of its leases is older than `lease` (+ `--tol`) | error |
| Fairness: the largest `waited` per file, and NPCs denied but never granted afterwards | INFO only (`FairnessLimit` is not set until T40) |

The T27 cooldown check also changes: a WaitCircle > Attack of an NPC that entered WaitCircle from Chase (`no_token`) and never attacked before has no Attack > WaitCircle to measure from, so it is skipped instead of being an error.

### 3.6 Wait/circle checks in `check_ailog.py` (T29)

Written and tested against the DEV logs of 1 and 2 Dec 2026 (all pass); first delivered as `check_ailog_T29_proposed.py` (project library, t29/) and now part of `check_ailog.py`. `EngageRadius` and `AttackCooldown` are read from the NPC's `PARAMS` row. The rules apply only to files with at least one `STATE_CHANGE` > WaitCircle that has `dist=`, so older logs still pass. The proposed version also treats `TOKEN_RELEASED` `approach_failed` like `attack_done` in the T28 rules (no "lost its token" warning).

| Rule | Result if broken |
|---|---|
| Chase > Attack and Chase > WaitCircle with `dist=`: dist at or below `EngageRadius` (+1 cm) | error |
| WaitCircle > Chase `target_left_range`: dist above `EngageRadius`, except after the death of the NPC's target (`target=` of its last state row), which is counted as INFO | error |
| Chase > WaitCircle `no_token`: a `TOKEN_DENIED` for that NPC at the same time_s, or the NPC is still waiting (its last DENIED is later than its last GRANTED) | error |
| Chase > WaitCircle `cooldown`: less than `AttackCooldown` after the NPC's last Attack > WaitCircle | error |
| Attack > WaitCircle `approach_failed`: right after (same time_s) `TOKEN_RELEASED` `approach_failed` for that NPC | error |
| Circling: WaitCircle stays longer than `AttackCooldown` that left with `moves=0` | INFO only |
| Fall-back condition: `NOTE` `fallback_due` rows per `why` | INFO only |

The "Wait/circle transitions match the state table" requirement of T29 is covered by the T19 check (every pair is a row of `DT_AllowedTransitions`).

### 3.7 Combat-feel checks in `check_ailog.py` (T28a to T31 and the attack queue, 3 Dec 2026)

Limits are read from the NPC's `PARAMS` row (`BurstPattern`, `EngageMax`, `EngageExtraBursts`); no evaluation threshold is set here (T40). Each rule only fires on rows the newer build writes, so older logs still pass. The committed-attack rules apply only to files of the T31 build (files with `QUEUE_POS` or `EVENT_CLEARED` `committed`).

| Rule | Result if broken |
|---|---|
| Attack > WaitCircle with `end=`: numeric `hits` and `burst`, `hits` at most `burst`, `hits` at least 1 when `end=done`, `burst` at most the largest `BurstPattern` value (not checked for the first burst logs, whose `PARAMS` wrote the pattern with commas) | error |
| Lease with renewal: the stale-token rule (3.5) measures a lease from its last `TOKEN_GRANTED` or `TOKEN_RENEWED`; `TOKEN_RENEWED` for an NPC that holds no token | error |
| Longest hold per file (grant to release, with the number of renewals) | INFO only |
| T31 build, only in files without `RECOVERY_START` (see 3.11): `STATE_CHANGE` Attack > WaitCircle `attack_interrupted` | warning |
| T31 build, only in files without `RECOVERY_START` (see 3.11): an `EVENT_ACCEPTED` STAGGERED for an NPC in Attack | error |
| T31 build: an `EVENT_ACCEPTED` HIT for an NPC in Attack not followed by `EVENT_CLEARED` `committed` with the same id at the same time_s | error |
| `ENGAGED` without a `DAMAGE` by `Player` on that NPC at the same time_s | error |
| `ENGAGED` for a second NPC on a target before `ENGAGE_END` of the first; `ENGAGE_END` for an NPC that is not the engaged one | error |
| T35 fix: `INVALID_TARGET why=gone` closes the engagement on that target; an `ENGAGE_END reason=target_gone` with nothing open is not an error | - |
| Engagement longer than `EngageMax` plus 1 s (the end is detected at the next token request) | warning |
| `TOKEN_GRANTED` `prio=engaged` for an NPC that is not engaged on that target | error |
| More `engaged_extra` renewals in one Attack than `EngageExtraBursts` | error |
| `QUEUE_POS` without `pos` at or above 0, or for an NPC after its `DEATH` | error |
| Queue: grants to a queued NPC that was not number 1 at that moment | INFO only |
| Circling summary: WaitCircle exits, total settles and shuffles, `prefr` range per NPC | INFO only |

### 3.8 Alarm, shout, ally-death and look-around checks in `check_ailog.py` (T30, 5 Dec 2026)

Only files with at least one `ALARM_RAISED` or `SHOUT` row are checked, so older logs still pass. `R_alarm`, `T_lose` and `T_search` are read from the NPC's `PARAMS` row. No evaluation threshold is set here (T40).

| Rule | Result if broken |
|---|---|
| `ALARM_RAISED` `why=enemy_seen` without a `STATE_CHANGE` > Chase `enemy_seen` or `enemy_resighted` by the same NPC at the same time_s | error |
| A second `ALARM_RAISED` (not `why=test`) for a group less than its `dedupe` (older logs: `cooldown`) after the last valid raise; a key C raise (`why=test`) resets the reference | error |
| `ALARM_RAISED` or `SHOUT` by an NPC after its `DEATH` | error |
| `STATE_CHANGE` > Chase `enemy_seen` without a `SHOUT` `cue=spot` by the same NPC at the same time_s (never-cut cue) | error |
| `SHOUT` `marker=!!` without an `ALARM_RAISED` by the same NPC at the same time_s | error |
| `EVENT_POSTED` ALARM with `tag=Alarm` from a source that has no earlier `ALARM_RAISED` | error |
| > Alert on ALARM or ALLY_DIED from Chase, WaitCircle or Attack, or at a `dist` above `R_alarm` | error |
| An accepted ALARM or ALLY_DIED within `R_alarm` for an NPC in Chase, WaitCircle or Attack without `EVENT_CLEARED` `engaged` | error |
| `DEATH` of an NPC without `EVENT_POSTED` ALLY_DIED at the same time_s for each living NPC of the same role; ALLY_DIED posted to another role | error |
| Alert > Search with a reason other than `spot_reached` | error |
| Search > home state earlier than `T_search` or later than `T_search` + 2 s after entering Search (timing checks, both searches) | error |
| Chase > Search after an `ally_spotted` chase: `T_lose` is timed from entering Chase (the NPC never saw the target) | error if earlier |
| Summaries: number of `ALARM_RAISED` and `SHOUT` (and how many with `sound=no`); look-around count, length range and how each ended; re-sightings from Search with a spot shout; time from `ALARM_RAISED` to each heard ALARM | INFO only |

### 3.9 Commitment-window checks in `check_ailog.py` (T31, 8 Dec 2026)

The window is the Attack state: it opens at `STATE_CHANGE` > Attack and closes at the NPC's next `STATE_CHANGE`. Only files with at least one `EVENT_QUEUED` `rule=commitment` are checked, so older logs still pass. `CanBreakCommitment` is read from `DT_EventPriority.csv` and `T_stale` from the NPC's `PARAMS` row. No evaluation threshold is set here (T40).

| Rule | Result if broken |
|---|---|
| `EVENT_ACCEPTED` for an NPC in Attack of an event with `CanBreakCommitment` false | error |
| `rule=commitment` for an NPC that is not in Attack, or on an event with `CanBreakCommitment` true | error |
| A held event without a later `EVENT_ACCEPTED` or `EVENT_EXPIRED` with the same id, an arbiter reset, or the end of the log within `T_stale` + 0.5 s (staleness is checked every 0.25 s, plus a margin) | error |
| Held events by outcome (accepted, expired, dropped by a reset, open at the end of the log) | INFO only |
| Finished windows: number, shortest, longest and median length | INFO only |

A held event that is accepted when the window closes has the same time_s as the `STATE_CHANGE` that leaves Attack.

### 3.10 Minimum dwell time checks in `check_ailog.py` (T32, 8 Dec 2026)

The dwell time starts at a `STATE_CHANGE` and lasts `T_dwell` (from the NPC's `PARAMS` row). The priority of a state is the `priority` of the `STATE_CHANGE` that entered it, or 6 if it is empty. The rules are judged only in files with at least one `EVENT_QUEUED` `rule=dwell`, so older logs still pass; `--dwell` applies them to any file. No evaluation threshold is set here (T40).

| Rule | Result if broken |
|---|---|
| A `STATE_CHANGE` less than `T_dwell` after the NPC's previous one, unless its event has a higher priority than the state it leaves, it leaves Attack, or it goes to Dead. The spawn state has no dwell time | error |
| `EVENT_ACCEPTED` during the dwell time of an event of equal or lower priority, unless `CanBreakCommitment` is true or an attack ended at the same time_s | error |
| `rule=dwell` outside a dwell time, or on an event that does not have to wait | error |
| A held event without a later `EVENT_ACCEPTED` or `EVENT_EXPIRED`, an arbiter reset, or the end of the log (as in 3.9) | error |
| State reversals (A > B > A) with B shorter than `T_dwell`; printed for every file | INFO only |
| Held events by outcome; state changes inside `T_dwell` by a higher priority | INFO only |

A run in which no event was held has no `rule=dwell` row. Use `--dwell` for such a run of the T32 build.

### 3.11 Recovery checks in `check_ailog.py` (T33, 8 Dec 2026)

Only files with at least one `RECOVERY_START` are checked, so older logs still pass. `StaggerTime` is read from the NPC's `PARAMS` row. No evaluation threshold is set here (T40).

| Check | Result |
| --- | --- |
| An accepted STAGGERED, or an accepted HIT outside Attack, without `RECOVERY_START` with that event at the same time_s; a `RECOVERY_START` without such an event (a HIT in Attack is `committed`) | error |
| `action` is not the state the NPC was in | error |
| Recovery from Attack (not death) without Attack > WaitCircle `attack_interrupted` before it, or with `token=yes` without `TOKEN_RELEASED` `attack_interrupted` | error |
| `attack_interrupted` without `RECOVERY_START` at the same time_s | error |
| `STATE_CHANGE` > Dead without `RECOVERY_START` DIED at the same time_s | error |
| A recovery without `RECOVERY_END`, unless the NPC dies or the log ends first | error |
| `took` is not the time since the first `RECOVERY_START`; `RECOVERY_END` less than `StaggerTime` after the last one; `again` or `state` does not match the rows | error |
| The NPC holds or gets a token, or deals damage, during its recovery | error |
| Number of recoveries by action, restarts, deaths in Attack, recovery times | INFO only |

A stagger right after an attack starts can make a WaitCircle > Attack > WaitCircle change shorter than `T_dwell`, which 3.10 prints as a state reversal. Whether such an interruption counts as an oscillation is for T40.

### 3.12 Stuck-watchdog checks in `check_ailog.py` (T34, 9 Dec 2026)

Only files with at least one `STUCK` or `STUCK_END` row are checked, so older logs still pass. `T_stuck` is read from the NPC's `PARAMS` row. No evaluation threshold is set here (T40). A Chase > Search with reason `stuck_fallback` is not a lost target, so the T20 `T_lose` check skips it.

| Check | Result |
| --- | --- |
| `STUCK` in a state other than Patrol, Hold post, Investigate, Alert, Chase or Search, after the NPC is Dead, or with `state=` not the NPC's state | error |
| Stages of one incident not in the order 1 > 2 > 3 (stage 3 with `after=alt_none` right after stage 1); `action=none` with a stage other than 1 | error |
| Two `STUCK` rows of an NPC less than `T_stuck` apart (0.3 s tolerance), except a row with `after=` | error |
| Stage 3 without `STUCK_END reason=fallback` at the same time_s; with `action=search` or `home`, or `post_here` from Alert, also without `STATE_CHANGE` `stuck_fallback`; a `stuck_fallback` change without its stage 3 row | error |
| `STUCK_END` without an open incident; `took` is not the time since the incident's first `STUCK` (0.05 s tolerance); `state_change` without a `STATE_CHANGE` to its `to=` state at the same time_s | error |
| T34b: `STUCK` with `src=approach_failed` in a state other than WaitCircle, or opening an incident after fewer than 2 `STATE_CHANGE` Attack > WaitCircle `approach_failed` in a row (reset by `attack_done`/`attack_interrupted` or a state other than Attack and WaitCircle); its incident opens at stage 2 (or stage 1 `none`, or stage 3 `after=alt_none`); stage 3 `chase` without `STATE_CHANGE` `stuck_fallback`; `src` with a value other than `approach_failed`. These rows are not held to the `T_stuck` spacing | error |
| An incident still open at the end of the log | warning |
| Incidents by end reason, `STUCK` rows by stage and action, incident times | INFO only |

### 3.13 Version checks and layer gating in `check_ailog.py` (T36, 12 Dec 2026)

The flags of a run are read from its `RUN_START` row and compared, by flag name, with the row of `DT_AIVersions.csv` (from `--tables`). A log without flags (from before T36) gets one warning and is judged as before, with every layer on.

| Check | Result |
| --- | --- |
| More than one `version` in the file; a version other than Baseline, Naive or Full; the file name's version differs from the column | error |
| A flag missing from `RUN_START` or not `on`/`off`; flags that differ from the `DT_AIVersions` row; no row for the version | error |
| `PARAMS` without `version=` of the run, or with flags that differ from `RUN_START` | error |
| `tokens_ready` `leases`/`engprio`, or a `TOKEN_*` `leases`, that differs from the run's flag (leases not compared after a `NOTE test_Z`) | error |
| `NOTE version_error` | error |
| `NOTE baseline_stub` with `scripted=off`; `NOTE recovery_off` with `recov=on`; `EVENT_PREEMPTED rule=latest` with `arb=on`; `RECOVERY_START` or `RECOVERY_END` with `recov=off` | error |
| `NOTE baseline_stub` in the file | warning: Baseline stub, not for evaluation (T53) |
| No flags in `RUN_START` | warning |
| The run's version and flags | INFO |

Layer gating: the rules of a layer whose flag is off are still run, but what they find is an INFO line `<version>: (layer off: ...) ...` instead of an error or warning. Gated: commitment (3.9, and the committed-attack rules of 3.7) with `commit`, dwell (3.10) with `dwell`, recovery (3.11) with `recov`, and the engaged rule of 3.8 (an arbiter rule) with `arb`. Format rules stay errors in every version. The token rules (3.5) and stuck rules (3.12) already follow the `leases=` and `action=none` written in the rows, so they stay errors. Since T35 the target-watchdog behaviour rules of 3.14 are gated with `tgtwd` (INFO lines `<version>: (layer off: target) ...`, with `kept_s`, how long NPCs kept an invalid target); the 3.14 format rules and "`action=none` exactly when `tgtwd=off`" stay errors.

### 3.14 Target-watchdog checks in `check_ailog.py` (T35, 13 Dec 2026)

Only files with an `INVALID_TARGET`, `RETARGET` or `NOTE ignored_invalid` row, or with `T_unreach` in a `PARAMS` row (the T35 build), are checked, so older logs still pass. No evaluation threshold is set here (T40). A Chase > Search with reason `target_invalid` is not a lost target, so the T20 `T_lose` check skips it. The dwell rule (3.10) does not hold a change with event TARGET_INVALID at the same time_s as the NPC's Attack > ... change (the event waited for the attack, see 3.9).

| Check | Result |
| --- | --- |
| `INVALID_TARGET` outside Chase, WaitCircle and Attack, or with `state=` not the NPC's state; `why` not `dead`, `gone`, `not_enemy` or `unreachable`; `unreachable` without a numeric `for`; `action` not `posted` or `none` | error |
| `action=none` with `tgtwd=on`, or `posted` with `tgtwd=off`; a `RETARGET` or `NOTE ignored_invalid` row with `tgtwd=off` | error |
| `why=dead` without an earlier `DEATH` of target_id; `action=posted` without `EVENT_POSTED` TARGET_INVALID of that NPC at the same time_s | error |
| An NPC in Chase, WaitCircle or Attack whose target (`target=` of its last state row, or its last `RETARGET`) dies, still in those states 0.55 s later (0.25 s check plus margin), without `INVALID_TARGET why=dead` | error (gated) |
| `tgtwd=on`: a second `INVALID_TARGET` while the NPC's incident is open; a `RETARGET` without an open incident; `why`/`from` that differ from its `INVALID_TARGET`; `took` not the incident time (0.05 s tolerance) | error |
| `RETARGET action=retarget` to the old target, to no target or to one that has died; from WaitCircle without `STATE_CHANGE` WaitCircle > Chase `retarget` at the same time_s; a `retarget` change without its `RETARGET` | error |
| `RETARGET action=search` without `STATE_CHANGE` > Search (or > Chase) `target_invalid` at the same time_s, and the reverse | error |
| `tgtwd=on`: `EVENT_POSTED` ENEMY_SEEN with a source that has died; `STATE_CHANGE` into Chase, WaitCircle or Attack with `target=` an actor that died more than 0.55 s before | error (gated) |
| An incident still open at the end of the log | warning |
| Incidents by `why`, endings by `action`, the longest `took`, ignored sightings by `why`; with `tgtwd=off` `kept_s` | INFO only |

### 3.15 Run-controller checks in `check_ailog.py` (T37, 22 Dec 2026)

Function `harness_checks`, run on every file. A harness run is a file whose scenario is not `DEV`. DEV files without `SCENARIO` rows are judged as before. No evaluation threshold is set here (T40). The rule numbers V1 to V7 and E1 to E6 are those of `scoring_oracle.md`.

| Check | Result |
| --- | --- |
| More than one scenario or seed in the file; a scenario other than `SC1` to `SC5`, `STRESS`, `DEV`, `TEST`, `TEST2`; a seed that is not a whole number; scenario or seed different from the file name | error |
| `DEV` with a seed other than 0; a harness run with seed 0 | error |
| Harness `RUN_END` with a reason other than `complete`, `timeout` or `aborted` | error |
| `NOTE run_error` in a run that does not end `reason=aborted` | error |
| A finished harness run with no setup row (unless a `run_error` stopped it); more than one setup row; a mark before the setup row or without one | error |
| Setup row without one of `map`, `seedset`, `seedidx`, `batch`, `run`, `timeout`, `subjects`, `n`; `timeout`, `n` or a `t.<kind>` that is not a number | error |
| `seedset` other than `Eval`, `Pilot`, `Manual`, `DEV`; `DEV` in a harness run, or another set in a DEV run | error |
| `spawn.<id>` that is not four numbers; `n` different from the number of `spawn.` keys; a subject without a `spawn.` key | error |
| `PARAMS` of a placed NPC before the setup row (the NPC was started too early) | error |
| Mark of a scheduled kind whose `planned` is missing or differs from `t.<kind>` by more than 0.006 s | error |
| Mark of a scheduled kind more than 0.05 s before its planned time | warning |
| Scheduled kind without a mark (V5) | warning; INFO if the run ended before its planned time |
| `stream` in some `PARAMS` rows but not in all, or not the value of the formula in section 3 | error |
| No `stream` in any `PARAMS` row of a harness run (a build before T37 sitting 4) | warning |
| How the run ended (`aborted` with its `why`), `run_error` rows, subjects, `n`, seed set, run and number of planned events | INFO only |

**`check_repeat.py`** (T37) reads several files together and changes none:

- **Manifest against files (V3),** with `--manifest`: for every manifest line there must be exactly one log whose setup row has that `batch` and `run`, with the same scenario, version, seed, seed set, seed index and map. It reports `ok`, `MISSING`, `DUPLICATE`, `MISMATCH` or `EXTRA`. `ok` only means that the file matches the plan: the `RUN_END` reason is printed next to it, and an `aborted` run also shows `ok`.
- **Same set-up (NF4):** all files with the same scenario and seed must have equal setup rows, ignoring `batch`, `run`, `seedset` and `seedidx`. It reports `MATCH` or `DIFF` with the keys that differ. With `--manifest` only the files of those batches are compared.
- **Resumed batch:** `StartAtRun` starts a new batch with its own id and a full manifest, so the skipped runs are `MISSING` in the new manifest, and the runs that were never played are `MISSING` in the old one. That is expected.

### 3.16 Player stand-in checks in `check_ailog.py` (T38, 23 Dec 2026)

Function `standin_checks`, only for files with at least one `PLAYER_ACTION` row, so older logs give the same result as before. No evaluation threshold is set here.

| Check | Result |
| --- | --- |
| npc_id other than `Player`; `act`, `phase` or `result` not in the lists of section 3; a `result` that does not fit the action; no `kind`; `x`, `y` or `took` not a number | error |
| `swing` outside an open `Attack`, without target_id, or `n` not counting up from 1 | error |
| A `start` while another action is open; an `end` or `swing` without its `start` | error |
| A `start` still open at the end of the log | INFO only |
| No setup row with `standin=yes`, or one without `route`, `p.start`, `p.show`, `p.hide` or `invuln` | error |
| `Move`, or any other action, of kind `show` or `hide` that ended `failed`, `interrupted` or `dead` (V6) | warning that names V6 |
| Route, `invuln`, and the actions with their results | INFO only |

**`check_standin.py`** (T38) reads several files together and changes none. It groups logs by scenario and seed and compares the `PLAYER_ACTION` rows across versions up to the start of the first `Attack`: the same actions, kinds and results in the same order, and the largest difference in start time and end position. It reports `MATCH`, `DIFF` or `SINGLE`. `--tol-time` (default 0.25 s) and `--tol-pos` (default 20 cm) are test tolerances, not evaluation limits. `--batch <id>` keeps only one batch, for a folder with runs from before and after a map change.

### 3.17 Sight checks in `check_ailog.py` (23 Dec 2026)

Function `sight_checks`, only for NPCs whose `PARAMS` row has `sight_rule=1`, so older logs give the same result as before. An NPC sees a target if its last `PERCEPTION` row for that target, in file order, is `SIGHT_GAINED`. After a `NOTE` `ignored_invalid` for the target this is unknown, and nothing is reported. No evaluation threshold is set here.

| Check | Result |
| --- | --- |
| `TOKEN_GRANTED` or `TOKEN_DENIED` for a target that the NPC does not see | error |
| Chase > Attack, Chase > WaitCircle or WaitCircle > Attack without sight of the target | error |
| `sight_blocked` on another transition than WaitCircle > Chase, or while the NPC sees the target | error |
| `sight_blocked` earlier than `T_dwell` after the loss of sight or after entering WaitCircle (tolerance 0.1 s, the step of `MeleeCheck`) | error |
| Number of `sight_blocked`, returns to WaitCircle or Attack within 1.5 s after one, longest time in Chase without sight | INFO only |

## 4. What the scoring needs from the log (T40)

The scoring definitions (oracle) are in `docs/eval/scoring_oracle.md` (T40, 14 Dec 2026). Its section 10 lists every record and key it reads; `tools/scoring/check_oracle_fields.py` checks that list against logs and this file. Its limits are named in `docs/eval/scoring_limits.csv` (values set later, frozen in T76).

Rule for later changes: a condition of the oracle may only read rows that every version (Baseline, Naive, Full) writes (`scoring_oracle.md` 1.1). Rows written only by the arbitration and recovery layer (`EVENT_*`, `RECOVERY_*`, `RETARGET`, `QUEUE_POS`, `ENGAGED`) are used for explanation and metrics only.

Planned fields (each gets its row in section 3 when it is built; built so far: E2, E6 and the record and setup row of E1, T37; the marks `show` and `hide` of E1, T38):

| # | Field | Needed by | Task |
|---|---|---|---|
| E1 | Record `SCENARIO`, its `setup` row and the function that writes marks: **built (T37)**. Marks `show` and `hide`: **built (T38)**, written by the stand-in when it starts the move. Still planned: the other marks of the scenarios (`block`, `stim`, `window_end`, `interrupt`, `kill`, `replace`, `goal_reached`) | run validity, all scenarios | T37 and T38 (built); marks T39, T54 to T57 |
| E2 | `RUN_END reason=complete\|timeout\|aborted` (harness level): **built (T37)** | run validity | T37 |
| E3 | `NOTE lkl_reached;dist=<cm>;after=<s>` once per Search | SC1 | T39 |
| E4 | `SCENARIO goal_reached` from the destination volume | SC2 | T54 |
| E5 | New record `TARGET_SET`: npc_id, role, target_id, detail `inst=<object name>;why=<reason>`, whenever the NPC's target changes, in every version | SC4 | T56 |
| E6 | Seeded randomness (Search time, search points, spawn places, schedule): **built (T37)** | SC1, NF4 | T37 |
| E7 | Baseline writes the same rows (`scoring_oracle.md` section 7) | all | T53 |
| E8 | `check_ailog.py` labels each error `format` or `behaviour` | run validity | T41 |

Rows the scenarios read today (unchanged from the T21 to T36 notes): SC1 `PERCEPTION`, `STATE_INIT`, `STATE_CHANGE`; SC2 `STUCK`, `STUCK_END`; SC3 `STATE_CHANGE` (`event`, `priority`); SC4 `STATE_CHANGE`, `TOKEN_*`, `DAMAGE`, `DEATH`; SC5 `TOKEN_*`, `STATE_CHANGE`; all `RUN_START`, `RUN_END`, `PARAMS`, `ILLEGAL_TRANSITION`. A file without `RUN_END` is excluded (validity rule V1).
