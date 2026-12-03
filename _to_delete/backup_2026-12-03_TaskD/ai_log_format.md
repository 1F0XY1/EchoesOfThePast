# AI event log format

**Version:** schema 1 (T21, drafted 23 Nov 2026; not yet in the repo)
**Suggested place:** `docs/eval/ai_log_format.md`
**Used by:** the logger (T21), the arbiter (T18), the states (T19, T20), the run controller (T37), the scoring definitions (T40) and the scoring scripts (T41, T59).

Change log (newest first):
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
| `RUN_END` | Logger, last row | detail: `reason=...` (`End Play in Editor` when PIE stops; `LEVEL_END` not seen yet; T37 adds `SUCCESS`, `FAIL`, `TIMEOUT`) |
| `PARAMS` | Controller on possess (T21) | npc_id, role, detail: the parameter values in use, as `key=value;...` |
| `PERCEPTION` | Perception handler (T16, wired in T21) | npc_id, role, target_id, detail: `SIGHT_GAINED`, `SIGHT_LOST` or `HEARD;tag=...` |
| `NOTE` | Test keys, `BPC_AttackTokens` Begin Play (T28) and `CheckFallBackCondition` (T29: `fallback_due;...`, at most once per WaitCircle stay) | npc_id, target_id (fall-back condition), detail |
| `EVENT_POSTED` | Arbiter `PostEvent` (T18) | event, priority, target_id (source), detail: `id=...;dist=...;<free text>` |
| `EVENT_ACCEPTED` | Arbiter (T18): the event becomes the active event | event, priority, target_id, detail: `id=...` |
| `EVENT_QUEUED` | Arbiter (T18): the event loses to the active event and waits | event, priority, target_id, detail: `id=...;behind=<active event>;rule=...` |
| `EVENT_EXPIRED` | Arbiter, staleness (T18): a queued event older than `T_stale` is dropped | event, priority, target_id, detail: `id=...;age=...` |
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

The test dummy (`BP_TestDummy`, role `TestDummy`, no AI controller) has a `BPC_Health` and writes `DAMAGE` and `DEATH` rows, but no `PARAMS` or `STATE_INIT` rows, and no state rows.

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
| `why`, `ratio`, `K`, `enemies`, `allies`, `health`, `H_low` | `NOTE` `fallback_due` (T29) | Fall-back condition: `why=outnumbered` (enemy-to-ally ratio within `EngageRadius` above `K`; the NPC itself counts as an ally) or `why=low_health` (health fraction below `H_low`). Logged only; the Fall back state comes in T51 |

Free text without `=` may follow the keys on `EVENT_POSTED` to say where the event came from: `sight` (perception), `from_damage` (ATTACKED posted on a non-lethal hit, T27), `health_zero` (DIED posted on death, T27), `test`, `test far`, `test near`, `test later`, `test far again` (test keys in `Lvl_Core_Test`). Scripts should not rely on this text.

On `EVENT_POSTED` ENEMY_IN_MELEE (T27) the detail shows `dist=` twice: once from the arbiter (distance to the source) and once from `MeleeCheck` (distance to the target). Both are distances in cm; scripts should read the first.

Since T19 (29 Nov 2026), `PostEvent` decides "accepted" with an `IsPending(Id)` check: the new event counts as accepted when it is no longer in the queue after evaluation. Before this fix, an event that was accepted and cleared in the same evaluation (for example ALLY_DIED out of range) also got an `EVENT_QUEUED` row behind itself (seen in `Saved/AILogs/DEV_Full_seed0_20261129-151314.csv`, `behind=ALLY_DIED;rule=order`). DEV logs written before the fix can contain such rows; that `rule=order` row is not a real tie.

### 3.2 State reason codes (T19)

The `reason=` value on `STATE_INIT`, `STATE_CHANGE`, `ILLEGAL_TRANSITION` and on the `EVENT_CLEARED` rows written by the states. "Seen" means the code appears in the DEV logs of 29 Nov 2026 (`Saved/AILogs/DEV_Full_seed0_20261129-*.csv`).

| Code | On record | Meaning | Seen |
|---|---|---|---|
| `init_patrol` | `STATE_INIT` | Spawn state Patrol (the NPC has a patrol route) | yes |
| `init_post` | `STATE_INIT` | Spawn state Hold post (no route; the placement location and rotation are the post) | yes |
| `noise` | `STATE_CHANGE` | Patrol or Hold post > Investigate on a NOISE event | yes |
| `ALARM`, `ALLY_DIED` | `STATE_CHANGE` | > Alert on a group event within `R_alarm`; the code is the event name | `ALARM` yes, `ALLY_DIED` not yet |
| `investigate_timeout` | `STATE_CHANGE` | Investigate > home state (Patrol or Hold post) after `T_investigate` | yes |
| `position_reached` | `STATE_CHANGE` | Alert > Hold post on arrival; the arrival point becomes the new post | yes |
| `test_illegal` | `ILLEGAL_TRANSITION` | Forced illegal change from test key H (Patrol or Hold post > Attack) | yes |
| `investigate_done` | `EVENT_CLEARED` | The NOISE is cleared after Investigate ended | yes |
| `alert_done` | `EVENT_CLEARED` | The ALARM or ALLY_DIED is cleared after Alert > Hold post | yes |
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
| `search_timeout` | `STATE_CHANGE` | Search > home state after `T_search` (T20) | yes |
| `search_done` | `EVENT_CLEARED` | The ENEMY_SEEN of the chase is cleared when Search ends (T20) | yes |
| `retarget` | `EVENT_POSTED` (free text) | ENEMY_SEEN posted by `CheckTargetSight` for another enemy in sight when the target is lost (T20) | not yet |
| `enemy_in_melee;target=<id>` | `STATE_CHANGE` | Chase > Attack on ENEMY_IN_MELEE (T27) | yes |
| `attack_done` | `STATE_CHANGE` | Attack > WaitCircle after a finished swing (T27) | yes |
| `attack_interrupted` | `STATE_CHANGE` | Attack > WaitCircle when the swing montage was interrupted, for example by a hit (event column STAGGERED) (T27) | yes |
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
| `target_dead` | `TOKEN_RELEASED` | The target died: its component releases every token and empties the queue (T28) | yes |
| `lease` | `TOKEN_EXPIRED` | The holder kept the token longer than `T_lease` (T28) | yes |
| `holder_dead` | `TOKEN_EXPIRED` | The holder is invalid or dead at the next request; backup for a holder that did not go through `HandleDeath` (T28) | not yet |
| `tokens_ready;lease=<s>;holders=0;max=n;leases=on\|off` | `NOTE` | `BPC_AttackTokens` Begin Play, one row per actor with the component (T28) | yes |
| `test_Z;leases=on\|off` | `NOTE` | Test key Z in `Lvl_Core_Test`: toggles `UseLeases` on the player's component (T28) | not yet |
| `target_left_range` | `STATE_CHANGE` | WaitCircle > Chase when the target is out of `AttackRange` (T27). Since T29 the limit is `EngageRadius` and the code is `target_left_range;dist=<cm>;moves=n`; the NPC keeps its place in the token queue. Also logged after the target died (with a small `dist`), until T35 handles invalid targets | yes |
| `attacked;by=<id>` | `STATE_CHANGE` | Patrol, Hold post, Investigate, Alert or Search > Chase on ATTACKED (T27) | yes |
| `attack_started` | `EVENT_CLEARED` | ENEMY_IN_MELEE cleared after Chase > Attack (T27) | yes |
| `no_attack` | `EVENT_CLEARED` | ENEMY_IN_MELEE cleared without an attack (`CanAttack` false) (T27) | yes |
| `stagger_end` | `EVENT_CLEARED` | HIT or STAGGERED cleared when `StaggerTime` ends (T27) | yes |
| `engaged` (ATTACKED) | `EVENT_CLEARED` | ATTACKED while the NPC is in Chase, WaitCircle or Attack; no state change (T27; re-targeting is T35) | yes |
| `attacked_done` | `EVENT_CLEARED` | ATTACKED cleared after > Chase (T27) | yes |
| `ignored` | `EVENT_CLEARED` | ATTACKED in a state that does not react to it (T27) | not yet |

`ALLY_DIED` posting on death (to living NPCs of the same faction, filtered by `R_alarm` on arrival) is **pending** (open question 7 in the T24 plan): nothing in the repo shows it was adopted, so no `EVENT_POSTED` free text (such as `ally_died`) is documented for it yet.

A state clears its event only after its state change, so `EVENT_CLEARED` follows the `STATE_CHANGE` row. Events the states do not handle yet stay active and get one `NOTE` row with detail `unhandled` (`unhandled_in_T19` in logs before T20, for example `DEV_Full_seed0_20261129-152048.csv`). Since T27, ENEMY_SEEN, ENEMY_IN_MELEE, HIT, STAGGERED, ATTACKED and DIED are all handled.

Death since T27 (plan step 16): `DEATH`, then at the same time_s `EVENT_POSTED` DIED (`health_zero`), `EVENT_PREEMPTED` of the active event if there was one (`by=DIED`), `EVENT_ACCEPTED` DIED, `STATE_CHANGE` X > Dead with event DIED and `health_zero;by=<id>`, and `EVENT_CLEARED` `reset;reason=dead;dropped=n` (seen in `DEV_Full_seed0_20261201-174142.csv`). A lethal hit posts no HIT, STAGGERED or ATTACKED.

### 3.3 Damage and death checks in `check_ailog.py` (T24)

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
| An NPC still in Attack after its token was taken away (`lease`, `target_dead`) | warning (stuck swing; T33/T34) |
| Every Attack > WaitCircle comes right after (same time_s) a `TOKEN_RELEASED` for that NPC with `attack_done` or `attack_interrupted`, unless its token was already taken away during the swing | error |
| With `leases=on`: an NPC's `DEATH` while holding a token is followed at the same time_s by `TOKEN_RELEASED` `reason=dead` | error |
| No `TOKEN_*` row for an NPC after its `DEATH` (except that release); no `TOKEN_GRANTED` for a target after the target's `DEATH` | error |
| Stale tokens (SC4 "0 stale tokens"): with `leases=on`, a `TOKEN_DENIED` on a target while one of its leases is older than `lease` (+ `--tol`) | error |
| Fairness: the largest `waited` per file, and NPCs denied but never granted afterwards | INFO only (`FairnessLimit` is not set until T40) |

The T27 cooldown check also changes: a WaitCircle > Attack of an NPC that entered WaitCircle from Chase (`no_token`) and never attacked before has no Attack > WaitCircle to measure from, so it is skipped instead of being an error.

### 3.6 Wait/circle checks for `check_ailog.py` (T29) — proposed, not yet in the script

Written and tested against the DEV logs of 1 and 2 Dec 2026 (all pass); the proposed script is `check_ailog_T29_proposed.py` in the project library (t29/). `EngageRadius` and `AttackCooldown` are read from the NPC's `PARAMS` row. The rules apply only to files with at least one `STATE_CHANGE` > WaitCircle that has `dist=`, so older logs still pass. The proposed version also treats `TOKEN_RELEASED` `approach_failed` like `attack_done` in the T28 rules (no "lost its token" warning).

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

## 4. What the scoring needs from the log (for T40)

Not results; only which rows each scenario's success condition will read.

| Scenario | Rows it relies on |
|---|---|
| SC1 Detection and loss | `STATE_INIT` (start state of each NPC), `PERCEPTION` SIGHT_GAINED / SIGHT_LOST, `STATE_CHANGE` Patrol>Chase, Chase>Search, Search>Patrol with `time_s` |
| SC2 Navigation disruption | `STATE_CHANGE`, plus watchdog and stuck records from T34 |
| SC3 Conflicting stimuli | `EVENT_POSTED` order, `EVENT_ACCEPTED`, `EVENT_PREEMPTED`, `EVENT_EXPIRED`, final `STATE_CHANGE`; `seq` for order within a frame |
| SC4 Interrupted actions | `EVENT_*`, `STATE_CHANGE`, token and recovery records from T28 and T33; `EVENT_ACCEPTED` HIT / STAGGERED and `STATE_CHANGE` Attack > WaitCircle `attack_interrupted` (event STAGGERED) (T27); `DEATH`, `EVENT_POSTED` DIED and `STATE_CHANGE` > Dead (invalid targets, T24, T27) |
| SC5 Group coordination | `TOKEN_GRANTED` / `TOKEN_DENIED` / `TOKEN_RELEASED` / `TOKEN_EXPIRED` (T28): `holders` never above `max`, `waited` for the fairness limit, NPCs denied but never granted; `STATE_CHANGE` > Attack only after `TOKEN_GRANTED` |
| All | `RUN_START`/`RUN_END` (a file without `RUN_END` is an incomplete run; T80 decides whether it is invalid), `PARAMS` (shows which parameter values a run used) |
