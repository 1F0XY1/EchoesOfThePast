# Scoring definitions (oracle) for the five evaluation scenarios

**Task:** T40. **Status:** draft for review, 14 Dec 2026. Not frozen: the limits, parameters and thresholds are frozen with a Git tag in T76.
**Source:** signed proposal, "Evaluation Plan and Success Criteria" (p. 18), FR10, NF2 to NF4 (p. 12), the state-transition and priority tables (p. 16); `docs/design/ai_spec.md`; `docs/design/Tables/*.csv`; `docs/eval/ai_log_format.md` (schema 1, state of 13 Dec 2026).
**Used by:** T41 and T59 (scoring scripts), T42 (pilot runs), T76 (freeze), T77 to T80 (recorded runs and invalid runs), T82 (statistics), the report.
**Limits:** `docs/eval/scoring_limits.csv`. Every limit is named there. Values are empty until Bekhan sets them.

Change log (newest first):
- 2026-12-23 (T38): the marks `show` and `hide` of E1 are built and written when the stand-in starts the move (4.1, sections 10 and 11); evidence for V6 named (2.1). No condition, target or limit value changed.
- 2026-12-22 (T37): conflict C3 decided (the Search jitter stays and is drawn from the run seed; pick of 14 Dec 2026, as given in the T37 brief); E2, E6 and the record and setup row of E1 are built (sections 10 and 11); field `PARAMS stream` added (section 10). No condition, target or limit value changed.
- 2026-12-14: first version (T40). Picks of 14 Dec: Bekhan's go-ahead "Do the task following the requirements step by step", given with the recommended answers to the nine questions of the T40 plan. Questions 1 to 3 are conflicts between documents. They are written below as the **recommended reading, provisional, waiting for Bekhan's confirmation** (section 8; C3 decided on 22 Dec, see above).

No result is in this file. Every result table stays empty until it is filled from recorded logs.

---

## 1. Principles

1. **The oracle comes from the tables.** As the proposal says (p. 18), a run is "scored automatically from the log against an oracle derived from the state-transition and priority tables" (`DT_AllowedTransitions.csv`, `DT_EventPriority.csv`, `ai_spec.md` sections 1 and 2).
2. **One oracle for all three versions.** Baseline, Naive and Full are scored by the same rules. A **condition** may only read rows that every version writes (1.1). Rows that only the arbitration and recovery layer writes can explain a result and feed metrics, but they never decide whether a run is correct.
3. **Behaviour, not bookkeeping.** Conditions judge what the NPC did (state changes, damage, token holding, movement incidents), not whether the arbiter wrote a particular row.
4. **No numbers in the rules.** AI parameters (`T_lose`, `T_search`, `T_dwell`, `T_stuck`, `T_lease`, `MaxAttackers`) are read from each NPC's `PARAMS` row in the run. Evaluation limits are read from `scoring_limits.csv`. The scripts never contain a typed limit.
5. **Limits are set before results are seen.** Each limit has a written derivation in `scoring_limits.csv`. Its value is chosen from that derivation before the pilot runs (T42). After T42 a value may only change with a dated, written reason in the change log of `scoring_limits.csv`, so that the limits are not fitted to the Full system's results.

### 1.1 Rows a condition may use

| Row | Written in every version because |
|---|---|
| `RUN_START`, `RUN_END`, `PARAMS`, `STATE_INIT`, `STATE_CHANGE`, `ILLEGAL_TRANSITION` | Logger and transition guard (T19, T21) are shared |
| `PERCEPTION` | AI Perception is shared |
| `DAMAGE`, `DEATH` | `BPC_Health` is shared |
| `TOKEN_GRANTED`, `TOKEN_DENIED`, `TOKEN_RELEASED`, `TOKEN_EXPIRED`, `TOKEN_RENEWED` | Attack tokens are shared ("the same ... attack tokens", proposal p. 18). Baseline: see section 7 |
| `STUCK`, `STUCK_END` | The stuck watchdog detects and logs in every version; with recovery off it writes `action=none` |
| `INVALID_TARGET` | The target watchdog detects in every version; with it off it writes `action=none` |
| `SCENARIO` (record and setup row built in T37; the scenarios' marks are planned, E1) | Written by the harness, not by the AI |
| `TARGET_SET` (planned, E5) | To be written by the shared controller in every version |
| `NOTE lkl_reached` (planned, E3) | To be written by the shared Search code in every version |

Rows used **only** for explanation and metrics: `EVENT_*`, `RECOVERY_START`, `RECOVERY_END`, `RETARGET`, `QUEUE_POS`, `ENGAGED`, `ENGAGE_END`, `ALARM_RAISED`, `SHOUT`, `NOTE` rows other than those above.

---

## 2. Run status

Every run file gets exactly one status.

| Status | When | Counted in |
|---|---|---|
| **Excluded** | Any validity rule V1 to V7 is broken | Listed in the exclusion table (section 9) with the rule and reason. Not in the success rate. The seed's pair is left out of McNemar's test for every comparison that includes this run (Q8) |
| **Correct** | Valid, and every condition of the scenario (section 4) and every general condition (section 3) holds for every scored NPC | Success rate, Wilson interval, McNemar |
| **Incorrect** | Valid, and at least one condition fails | Same as correct. The IDs of the failed conditions are listed per run |

### 2.1 Validity rules (harness and file faults only, never AI behaviour)

| ID | Rule |
|---|---|
| V1 | The file has `RUN_START` as its first row and `RUN_END` as its last row |
| V2 | `check_ailog.py` reports no **format** error: columns, `seq`, record and enum names, and the version checks of `ai_log_format.md` 3.13. Behaviour errors of the checker are **not** validity faults (the checker labels them from T41 on, E8) |
| V3 | `scenario`, `version` and `seed` are the same on every row, match the file name and the run plan of T37, and the flags of `RUN_START` match the version's row of `DT_AIVersions.csv` |
| V4 | No `NOTE baseline_stub` (Baseline runs count only after T53), no `NOTE version_error`, no test-key `NOTE` (`test_*`) |
| V5 | Every harness action that the `SCENARIO setup` row plans has its `SCENARIO` mark in the log (E1) |
| V6 | The scripted player stand-in did what the seed asked (for example it reached its hide point and was not seen again during the hide phase in SC1). A stand-in fault is a harness fault. Evidence (T38): the `PLAYER_ACTION` rows. A `show` or `hide` that did not end `result=reached` is a `WARNING V6` of `check_ailog.py`. The checker does not judge "not seen again": that is read from `PERCEPTION SIGHT_GAINED` with target `Player` |
| V7 | `RUN_END reason=complete` or `reason=timeout` (Q9). `aborted`, a crash or a manual stop is excluded |

A **timeout is not automatically invalid.** When the harness worked (V5, V6 hold) and the AI never finished its part, the run is valid and incorrect.

### 2.2 Who is scored (Q6)

The run controller names the **subject NPCs** in the `SCENARIO setup` row (key `subjects=`, ids separated by `|`). SC1 to SC4 score only the subjects. SC5 scores every defender whose target is the player. A run is correct only if every scored NPC meets every condition. NPCs that are not subjects (for example NPCs alerted by a group alarm) are not scored.

---

## 3. General conditions (every scenario, every scored NPC) (Q7)

| ID | Condition | Rows |
|---|---|---|
| G1 | No `ILLEGAL_TRANSITION` row (a state change that is not a row of `DT_AllowedTransitions.csv`; the T19 guard runs in every version) | `ILLEGAL_TRANSITION` |
| G2 | No permanent stuck state: no `STUCK` incident still open at `RUN_END` (no `STUCK_END` after its last `STUCK`) | `STUCK`, `STUCK_END` |
| G3 | No token deadlock (3.1) on any target of a scored NPC | `TOKEN_*`, `STATE_CHANGE`, `DEATH` |

G2 and G3 are the hard criteria of NF2 ("no permanent stuck state and no token deadlock in any recorded run"). G1 follows from the oracle being derived from the transition table.

### 3.1 Shared definitions

- **Engaged family:** Chase, WaitCircle, Attack (the states in which an NPC has a target).
- **Home state:** Patrol, or Hold post for an NPC with a post (`STATE_INIT reason=init_patrol` or `init_post`). The proposal writes "Patrol"; `DT_AllowedTransitions.csv` has `Search_HoldPost` and `Investigate_HoldPost`, so both count.
- **State at time t:** the `to_state` of the NPC's last `STATE_INIT` or `STATE_CHANGE` with `time_s` ≤ t (and the highest `seq` among rows at the same time).
- **Oscillation** (proposal p. 18, "state reversals within the dwell time"): three consecutive states A > B > A of one NPC in which B lasted less than `T_dwell` (from the NPC's `PARAMS` row; the value is the same in every version). **Not counted** (Q5b): a change into Dead, and a change whose `event` column has priority 1 in `DT_EventPriority.csv` (HIT, STAGGERED, DIED), because priority 1 "always pre-empts".
- **Stale token:** rebuild the holders of each target from `TOKEN_GRANTED` (+1) and `TOKEN_RELEASED` / `TOKEN_EXPIRED` (−1). A held token is stale when (a) its holder has a `DEATH` row more than `StaleTol` ago, or (b) its holder has been out of Attack for more than `StaleTol`, or (c) its lease, counted from the holder's last `TOKEN_GRANTED` or `TOKEN_RENEWED` on that target, is older than `T_lease` + `StaleTol`. Rule (c) applies in every version: with leases off a token simply stays stale.
- **Waiting NPC:** an NPC whose last `TOKEN_DENIED` on a target is later than its last `TOKEN_GRANTED` on that target, while it is alive, its target is alive, and it is in the engaged family.
- **Token deadlock:** a target that, for a continuous period of at least `DeadlockTime`, has at least one waiting NPC, no `TOKEN_GRANTED`, and only stale tokens held.
- **Same moment:** `time_s` equal within `--tol` of the checker.
- **Invalidation time t_inv:** for a target that dies, its `DEATH` row; for a replaced player, the `SCENARIO replace` mark.

---

## 4. Scenario conditions

Text in quotes is the proposal's (p. 18). Targets are the proposal's **provisional** values; T76 replaces them with values from the pilot runs.

### 4.1 SC1 Detection and loss (TQ1). Target ≥ 90 % correct, 0 stuck

"Patrol to Chase within the reaction limit after first sight; Search at the last known location after T_lose; Patrol after T_search; no oscillation."

**Harness (E1):** `SCENARIO show` (the stand-in steps into the subject's view), `SCENARIO hide` (the stand-in breaks line of sight and stays hidden until `RUN_END`).

Built in T38: both marks are written when the stand-in **starts** the move, not when it arrives. Reason: 1.1 reads the first `SIGHT_GAINED` after `show` and 1.2 the last `SIGHT_LOST` after `hide`, and both can come while the stand-in is still moving. For a short time after `hide` the stand-in can still be in view. When it arrived is in `PLAYER_ACTION phase=end`.

| ID | Condition, per subject | Rows |
|---|---|---|
| 1.1 | **Reaction.** t0 = the subject's first `PERCEPTION SIGHT_GAINED` with `target_id=Player` after `show`. t1 = its first `STATE_CHANGE` to Chase after t0. Correct if t1 exists and t1 − t0 ≤ `ReactionLimit` | `PERCEPTION`, `STATE_CHANGE`, `SCENARIO` |
| 1.2 | **Loss.** tL = the subject's last `PERCEPTION SIGHT_LOST` (target `Player`) after `hide`. tS = its next `STATE_CHANGE` Chase > Search. Correct if `T_lose` − `Tol` ≤ tS − tL ≤ `T_lose` + `LoseTol` | `PERCEPTION`, `STATE_CHANGE`, `PARAMS` |
| 1.3 | **Last known location.** During that Search the subject writes `NOTE lkl_reached` (it came within `LKLRadius` of the last known location) | `NOTE lkl_reached` (planned, E3) |
| 1.4 | **Return.** tP = the subject's `STATE_CHANGE` Search > home state with reason `search_timeout`. Correct if `T_search` − `Tol` ≤ tP − tS ≤ `T_search` + `SearchJitter` + `Tol` (C3, decided) | `STATE_CHANGE`, `PARAMS` |
| 1.5 | **No oscillation** (3.1) between `RUN_START` and tP | `STATE_INIT`, `STATE_CHANGE`, `PARAMS` |

"0 stuck" = G2 (no permanent stuck state; provisional, conflict C2). Stuck incidents that recover are a metric.

**Metrics:** reaction latency (t1 − t0); loss delay (tS − tL); search length (tP − tS); oscillations; stuck incidents.

### 4.2 SC2 Navigation disruption (TQ1). Target ≥ 90 % correct, 0 stuck

"Path blocked mid-route: NPC replans within the limit and reaches the destination, an alternative or a fall-back point; never stuck longer than T_stuck."

**Harness (E1, E4):** `SCENARIO block;obstacle=<id>` (the obstacle is placed on the subject's route), `SCENARIO goal_reached;npc=<id>` (the subject enters the destination volume).

| ID | Condition, per subject | Rows |
|---|---|---|
| 2.1 | **Arrives.** After `block`, within `ArriveLimit`: a `SCENARIO goal_reached` for the subject, or a `STUCK_END` of the subject with `reason=reached`, `alt_reached` or `fallback` | `SCENARIO`, `STUCK_END` |
| 2.2 | **Never stuck without action** (provisional, conflict C2): no `STUCK` row of the subject with `action=none`, and no two consecutive `STUCK` rows of one incident more than `T_stuck` + `StuckTol` apart (rows with `after=` are exempt, as in the checker, 3.12) | `STUCK`, `PARAMS` |

"0 stuck" = G2. "Replans within the limit" is judged through 2.1 and 2.2: the log has no row for a NavMesh replan that succeeds without a stuck incident, so a quick replan passes by arriving, and a slow one fails 2.2 or 2.1.

**Metrics:** time from `block` to arrival; stuck incidents per run, highest stage, `took`; how the run ended (destination, alternative, fall-back).

### 4.3 SC3 Conflicting stimuli (TQ1). Target ≥ 90 % correct

"Noise, alarm and sighting arrive within a short window in seeded order: the final state follows the priority table and no state oscillation occurs."

**Harness (E1):** `SCENARIO stim;kind=noise|alarm|sight` at each delivery (the seed sets order and gaps), `SCENARIO window_end` after the last one. The stand-in stays in the subject's sight until te (requirement for T55; if it does not, V6 excludes the run).

**Expected final state,** derived from `DT_EventPriority.csv` and `ai_spec.md` section 2: sighting (priority 3) wins over alarm (priority 4) and noise (priority 5); an alarm changes nothing while the NPC is engaged with a valid target; a noise acts only if no event of priority 1 to 4 is active. With all three stimuli the expected state is the **engaged family**.

| ID | Condition, per subject | Rows |
|---|---|---|
| 3.1 | **Final state.** The subject's state at te = `window_end` + `SettleTime` is in the engaged family | `STATE_CHANGE`, `SCENARIO` |
| 3.2 | **No priority inversion.** Between the first `stim` and te, no `STATE_CHANGE` of the subject whose `priority` is lower (a higher number) than that of a state change it already made in this window, unless the change is to a state the table allows after that event (for example Attack > WaitCircle). In practice: no Chase/WaitCircle/Attack > Investigate or > Alert after the sighting, no Alert > Investigate after the alarm | `STATE_CHANGE` (`event`, `priority`) |
| 3.3 | **No oscillation** (3.1) between the first `stim` and te | `STATE_CHANGE`, `PARAMS` |

**Metrics:** state changes in the window; time from the first `stim` to the final state; arbiter outcomes (`EVENT_QUEUED`, `EVENT_PREEMPTED`, `EVENT_EXPIRED`) for explanation only.

### 4.4 SC4 Interrupted actions and invalid targets (TQ1). Target ≥ 90 % correct, 0 stale tokens

"Hit or alarm during an attack, target death mid-chase, target actor replaced: commitment rule respected, token released, valid new target or Search within the limit."

**Run structure (Q5a):** every run has three phases in this order, with seeded timing:
- (a) **Interrupt:** while a subject is in Attack, the harness delivers a stagger hit, a normal hit or an alarm (the seed picks one) and writes `SCENARIO interrupt;kind=stagger|hit|alarm;npc=<id>`.
- (b) **Target death:** a second target (the test dummy or an ally, so the player stays alive) dies while a subject chases it: `SCENARIO kill;target=<id>`.
- (c) **Replacement:** the player pawn is replaced while a subject chases it: `SCENARIO replace`.

| ID | Condition, per subject | Rows |
|---|---|---|
| 4.1 | **Commitment respected.** Every `STATE_CHANGE` out of Attack has reason `attack_done`, `approach_failed`, `target_dead`, `target_gone`, `target_unreachable`, goes to Dead, or is `attack_interrupted` with an event that may break the window. Provisional (conflict C1): STAGGERED and DIED may break it, HIT may not (as built in T31 and T33). Any other exit fails | `STATE_CHANGE`, `DT_EventPriority.csv` |
| 4.2 | **Interrupt handled.** Phase (a): with `kind=stagger`, the subject leaves Attack with `attack_interrupted` at the same moment as the hit. With `kind=hit` or `kind=alarm`, it does not leave Attack before the swing ends, and after the attack it does not change to Alert while its target is valid (priority 4 rule) | `STATE_CHANGE`, `SCENARIO` |
| 4.3 | **Token released.** No stale token (3.1) at any moment of the run | `TOKEN_*`, `STATE_CHANGE`, `DEATH` |
| 4.4 | **Valid new target or Search.** Phases (b) and (c): within `RetargetLimit` after t_inv, the subject either changes to Search, or has a `TARGET_SET` to a living actor that is not the invalid one (in phase c, the new pawn: same id `Player`, different `inst`) | `STATE_CHANGE`, `DEATH`, `SCENARIO`, `TARGET_SET` (planned, E5) |
| 4.5 | **No attack on an invalid target.** After t_inv + `RetargetLimit`, no `DAMAGE` caused by the subject on the invalid target and no `STATE_CHANGE` > Attack towards it | `DAMAGE`, `STATE_CHANGE` |

**Metrics:** time from t_inv to Search or a new target; time from the interrupt to the next stable state; stale tokens per run and longest stale time; `RECOVERY_END took` (Full only, explanation).

### 4.5 SC5 Group coordination under load (TQ1). Target ≥ 90 % correct, 0 deadlocks

"N defenders against the player: never more than the maximum simultaneous attackers, every waiting NPC receives a token within the fairness limit, no deadlock."

**Harness (E1):** `SCENARIO setup` names N (`n=`). The stand-in does not die during the run (requirement for T38 and T57).

| ID | Condition | Rows |
|---|---|---|
| 5.1 | **Max attackers.** At no moment are more NPCs in Attack with the player as target than `MaxAttackers` (from `PARAMS`). Counted from state rows, so it also works if Baseline has no tokens | `STATE_CHANGE`, `PARAMS` |
| 5.2 | **Fairness.** Every waiting period, from an NPC's `TOKEN_DENIED` to its next `TOKEN_GRANTED` on the same target, is at most `FairnessLimit`. A wait that ends because the NPC dies, its target dies, or it leaves the engaged family is not a failure if it was within the limit at that moment. A wait still open at `RUN_END` fails only if it is already longer than the limit | `TOKEN_DENIED`, `TOKEN_GRANTED`, `STATE_CHANGE`, `DEATH` |

"0 deadlocks" = G3.

**Metrics:** longest wait; waits per NPC; highest number of simultaneous attackers; stale tokens; grants out of queue order (`QUEUE_POS`, `prio=engaged`; Full only, explanation). Note: in Full the engaged NPC may go first (T28c), which can lengthen other waits. 5.2 measures that as it is.

---

## 5. Metrics per run (reported, not pass or fail)

The proposal (p. 18) lists: decision correctness, incorrect transitions, oscillations, stuck incidents, stale or deadlocked tokens, recovery time and reaction latency.

| Metric | Definition | Rows |
|---|---|---|
| Decision correctness | Run status (section 2) | all |
| Incorrect transitions | Number of `ILLEGAL_TRANSITION` rows of scored NPCs, plus the number of failed 3.2 and 4.1 checks | `ILLEGAL_TRANSITION`, `STATE_CHANGE` |
| Oscillations | Number of oscillations (3.1) of scored NPCs | `STATE_CHANGE`, `PARAMS` |
| Stuck incidents | Number of `STUCK` incidents (first `STUCK` to `STUCK_END` or `RUN_END`), and how many were open at the end | `STUCK`, `STUCK_END` |
| Stale tokens | Number of tokens that became stale, and the longest stale time | `TOKEN_*`, `STATE_CHANGE`, `DEATH` |
| Deadlocks | Number of deadlock periods (3.1) | same |
| Recovery time | From the interrupt (`SCENARIO interrupt`, or t_inv) to the subject's next state change into a state that is not Attack, or to Search or a new `TARGET_SET`. From state rows, so it exists in every version (`RECOVERY_END took` is Full only and kept for explanation) | `STATE_CHANGE`, `TARGET_SET`, `SCENARIO` |
| Reaction latency | 1.1: t1 − t0 | `PERCEPTION`, `STATE_CHANGE` |

---

## 6. Statistics (T82, for reference)

Per scenario and version: success rate over valid runs with a 95 % Wilson interval. Full against Naive and Full against Baseline: McNemar's test on the seed pairs in which both runs are valid; differences in proportions as effect sizes (proposal p. 18). Primary criterion: Full significantly better than Naive (p < 0.05) in at least four of the five scenarios, and not worse than Baseline in any.

Seeds (Q8): the 30 evaluation seeds are the same for every version. The pilot runs (T42) use seeds that are **not** among the 30 evaluation seeds, so tuning never sees the test seeds. Both seed lists are in `docs/eval/run_plan.md` and `DT_Seeds` (T37).

---

## 7. Version notes

- **Baseline** is a stub until T53 and is excluded by V4. For this oracle to score it, T53's scripted tree must write: `STATE_INIT` and `STATE_CHANGE` with the state names of `ai_spec.md` section 1, `PERCEPTION`, the stuck watchdog in detect mode, `TARGET_SET`, and either the shared token component (then 5.2 and G3 apply as written) or no tokens (then 5.1 still applies; 5.2 and G3 need a decision in T53).
- **Naive:** the T36 Naive tests are still open. This oracle assumes that Naive writes the same row types as Full (T36 design). The DEV logs of 13 Dec 2026 are consistent with that; confirm when T36 is closed. A later change to what Naive does changes the report's description of Naive, not this oracle.

---

## 8. Conflicts between documents (C1 and C2 open, provisional readings above; C3 decided)

| ID | Conflict | Provisional reading used here | To decide |
|---|---|---|---|
| C1 | **Hit during an attack.** The proposal's priority table: priority 1 "death, stagger or hit reaction" "always pre-empts"; `DT_EventPriority.csv` has HIT `CanBreakCommitment=True`. The proposal's commitment text and the build (T31, T33): only death or stagger interrupts a swing; a normal HIT is cleared `committed`. Also open in `ai_spec.md` section 6 since 8 Dec | 4.1 and 4.2: STAGGERED and DIED may break the window, HIT may not. If confirmed, `DT_EventPriority` HIT `CanBreakCommitment` should be set to False in a later editor task so the table matches | Bekhan, before T41 |
| C2 | **"Never stuck longer than T_stuck" (SC2) and "0 stuck" (SC1, SC2)** against the staged watchdog (T34), whose stages 2 and 3 each come another `T_stuck` later; NF2 speaks of "permanent" stuck states | 2.2: never longer than `T_stuck` (+ `StuckTol`) without progress **or** a new recovery step; "0 stuck" = G2, no permanent stuck state | Bekhan, before T41 |
| C3 | **Search timing.** The proposal: "Patrol after T_search". Build since T30: `T_search` plus a random 0 to 2 s | 1.4: accept `T_search` to `T_search` + `SearchJitter` + `Tol`. `SearchJitter` is the build's upper bound, 2 s; Bekhan writes it into `scoring_limits.csv` | **Decided:** the jitter stays and is drawn from the run seed through the NPC's stream (built in T37, E6) |

---

## 9. Result tables (empty until recorded runs)

### 9.1 Success per scenario and version

| Scenario | Version | Valid runs | Correct | Success rate | 95 % Wilson interval |
|---|---|---|---|---|---|
| SC1 | Baseline | | | | |
| SC1 | Naive | | | | |
| SC1 | Full | | | | |
| SC2 | Baseline | | | | |
| SC2 | Naive | | | | |
| SC2 | Full | | | | |
| SC3 | Baseline | | | | |
| SC3 | Naive | | | | |
| SC3 | Full | | | | |
| SC4 | Baseline | | | | |
| SC4 | Naive | | | | |
| SC4 | Full | | | | |
| SC5 | Baseline | | | | |
| SC5 | Naive | | | | |
| SC5 | Full | | | | |

### 9.2 Excluded runs

| File | Scenario | Version | Seed | Rule (V1 to V7) | Reason |
|---|---|---|---|---|---|
| | | | | | |

### 9.3 Failed conditions per run (filled by the script)

| File | Status | Failed conditions |
|---|---|---|
| | | |

---

## 10. Fields this oracle reads

Machine-readable list for `tools/scoring/check_oracle_fields.py`. One field per line: `record | key | used in | planned`. `key` is a detail key, a reason code or `-` (the record itself). `planned` is empty for fields that exist, or names the planned item (section 11).

```fields
RUN_START | - | V1, V3 |
RUN_START | arb | V3 |
RUN_END | - | V1, V7 |
RUN_END | reason=complete | V7 |
PARAMS | T_lose | 1.2 |
PARAMS | T_search | 1.4 |
PARAMS | T_dwell | 3.1 oscillation |
PARAMS | T_stuck | 2.2 |
PARAMS | T_lease | 3.1 stale token |
PARAMS | MaxAttackers | 5.1 |
PARAMS | stream | NF4 |
STATE_INIT | init_patrol | 3.1 home state |
STATE_CHANGE | - | 1.1 to 5.2 |
STATE_CHANGE | search_timeout | 1.4 |
STATE_CHANGE | sight_lost | 1.2 |
STATE_CHANGE | attack_done | 4.1 |
STATE_CHANGE | attack_interrupted | 4.1, 4.2 |
STATE_CHANGE | target_dead | 4.1 |
STATE_CHANGE | target_gone | 4.1 |
STATE_CHANGE | approach_failed | 4.1 |
ILLEGAL_TRANSITION | - | G1 |
PERCEPTION | SIGHT_GAINED | 1.1 |
PERCEPTION | SIGHT_LOST | 1.2 |
DAMAGE | - | 4.5 |
DEATH | - | 3.1, 4.4 |
TOKEN_GRANTED | waited | 5.2 |
TOKEN_DENIED | ahead | 5.2 |
TOKEN_RELEASED | reason | 3.1 stale token |
TOKEN_EXPIRED | reason | 3.1 stale token |
TOKEN_RENEWED | - | 3.1 stale token |
STUCK | action | 2.2, G2 |
STUCK | stage | 2.2 |
STUCK_END | reason | 2.1, G2 |
INVALID_TARGET | action | metric |
SCENARIO | setup | V5 |
SCENARIO | subjects | who is scored (2.2) |
SCENARIO | show | 1.1 |
SCENARIO | hide | 1.2, V6 |
SCENARIO | block | 2.1 | E1 (T54)
SCENARIO | goal_reached | 2.1 | E4 (T54)
SCENARIO | stim | 3.1 to 3.3 | E1 (T55)
SCENARIO | window_end | 3.1 | E1 (T55)
SCENARIO | interrupt | 4.2 | E1 (T56)
SCENARIO | kill | 4.4 | E1 (T56)
SCENARIO | replace | 4.4 | E1 (T56)
NOTE | lkl_reached | 1.3 | E3 (T39)
TARGET_SET | inst | 4.4 | E5 (T56)
```

---

## 11. Planned log fields

Built so far (T37, 22 Dec 2026): E2, E6, and the record and setup row of E1. T38, 23 Dec 2026: the marks `show` and `hide` of E1. As built they are described in `ai_log_format.md` section 3.

| # | Field | Needed by | Task | Kind of work |
|---|---|---|---|---|
| E1 | **Record and `setup` row built (T37); marks `show` and `hide` built (T38); the other scenario marks planned.** New record `SCENARIO` (added at the end of `E_LogRecord`): one `setup` row after `RUN_START` (`subjects=`, `n=`, and the seeded values: spawn places and event times; obstacle id and interrupt kind come with their maps), and one row per harness action (`show`, `hide`, `block`, `stim`, `window_end`, `interrupt`, `kill`, `replace`, `goal_reached`) at the moment it happens | V5, all scenarios | T37 (record and `setup`), T38 (stand-in marks), T39, T54 to T57 (map marks) | editor; doc; `RECORDS` in the checker |
| E2 | **Built (T37).** `RUN_END reason=complete\|timeout\|aborted` (harness level; only the oracle says "correct") (Q9) | V7 | T37 | editor |
| E3 | `NOTE lkl_reached;dist=<cm>;after=<s>`, once per Search, when the NPC first comes within `LKLRadius` of the last known location | 1.3 | T39 | editor |
| E4 | `SCENARIO goal_reached` from the destination volume. Optional: a row for a successful NavMesh replan, only if replan latency is wanted as a number | 2.1 | T54 | editor |
| E5 | New record `TARGET_SET`: npc_id, role, target_id; detail `inst=<object name>;why=<reason>`; written whenever the NPC's target changes, in every version | 4.4, 4.5, recovery time | T56 (or before T42 if SC4 is piloted) | editor; doc; checker |
| E6 | **Built (T37).** Seeded randomness: the Search jitter (T30) and any other random choice drawn from the run seed | 1.4, NF4 | T37 | editor |
| E7 | Baseline writes the rows of section 7 | all (Baseline) | T53 | editor |
| E8 | `check_ailog.py` labels each error `format` or `behaviour` | V2 | T41 | Python |
