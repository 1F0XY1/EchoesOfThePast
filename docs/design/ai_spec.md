# AI specification

**Version:** v1 (from the signed proposal)
**Source:** *FYP_Proposal_Rashidbekov_Signed_Final*, Proposed Methodology, "NPC decision architecture" (p. 16). The two tables and the rules below are copied from that section. The parameter and event-type lists come from issue T05.
**Decision framework:** Behavior Tree (decision 001, `docs/decisions/001_decision_framework_final.docx`, T08).

Change log (newest first; one dated line per change):
- 2026-12-23: sight before attack (Bekhan's go-ahead "yes fix it"): an NPC asks for an attack token, attacks and stays in Wait/circle only while it sees its target; new transition reason `sight_blocked` (Wait/circle > Chase); Chase and Wait/circle rows of section 1; new paragraph "Sight before attack" in section 3; open point "Token request without sight" closed (section 6). Same in Baseline, Naive and Full, no version flag. No table or parameter value changed.
- 2026-12-23: player stand-in (T38): new bullet "Player stand-in" and the `After` field in section 3 "Harness (T37)"; the engaged rule (T28c) also counts hits by an attacker with id `Player`; new open point "Token request without sight" (section 6). No rule, table or parameter value changed.
- 2026-12-22: run controller and seeded randomness (T37): new section 3 "Harness (T37)"; the random part of the Search time and the search points are drawn from each NPC's seeded stream; the Patrol and Search waits are exactly 1.5 s (before: 1.5 s with a random deviation of 0.5 s); open point "Search timing" closed (section 6). No parameter value changed.
- 2026-12-14: scoring definitions (T40, `docs/eval/scoring_oracle.md`): `ReactionLimit` and `FairnessLimit` are evaluation limits kept in `docs/eval/scoring_limits.csv` with the other limits (section 4); two open points added and the hit point linked to the oracle (section 6). No rule, table or parameter value changed.
- 2026-12-13 (T35 fix, after Bekhan's test runs, his go-ahead "Can you fix it"): an attack ends at once when its target is dead or gone (no swing at a dead target, the walk-in stops); the unreachable check also runs in Attack and an NPC does not engage (token request) a target it has flagged unreachable; with the watchdog on, Wait/circle no longer goes to Chase for a dead or gone target; the player's engagement ends (`target_gone`) when the pawn is destroyed; `GetNPCId` returns `None` for a destroyed actor; a queued sighting of a destroyed actor is dropped. See "T35 fix" under "Implemented in T35".

- 2026-12-13: target watchdog with re-targeting (T35): section 3 "Implemented in T35", the Watchdogs bullet and the `UseTargetWatchdog` row of "Versions (T36)"; Wait/circle can now go to Search (new row `WaitCircle_Search`, section 1); new parameter `T_unreach` (section 4). Picks of 13 Dec (from the T35 plan, Bekhan's go-ahead "do the task"): Q1 dead or non-enemy actors are ignored as targets only when `UseTargetWatchdog` is on; Q2 an unreachable target counts as invalid after `T_unreach`; Q3 a replaced player (old pawn destroyed, new pawn) counts as `gone`; Q4 the new `WaitCircle_Search` row. Start value, not a result.
- 2026-12-12: version switch (T36): three versions, Baseline, Naive and Full, chosen by `AIVersion` on the game instance and switched by the flags of `DT_AIVersions`; section 3 "Versions (T36)". Baseline is a stub until T53. No parameter changed.
- 2026-12-12: T34b (Bekhan's choice of 12 Dec): the stuck watchdog also takes over a walk-in that is blocked twice in a row (Attack/Wait-circle), see "Blocked walk-in" under "Implemented in T34". No parameter changed.
- 2026-12-12: T34 fix (Bekhan's choice of 12 Dec): a stuck incident stays open when the destination changes less than `T_stuck` after the watchdog's own stage 1 or 2, so a blocked patrol now reaches the detour and stage 3. No parameter changed.

- 2026-12-09: stuck navigation watchdog with staged recovery (T34): section 3 "Implemented in T34" and the Watchdogs bullet; four new parameters `StuckMinProgress`, `StuckMinMove`, `StuckArriveTol`, `StuckAltRadius` (section 4). Stage 3 "fall back" is a navigation fall back, not the T51 FallBack state (decision of 9 Dec). Start values, not results.
- 2026-12-08: recovery protocol (T33): a stagger hit (damage type `DMG_Stagger`) interrupts an attack, a normal hit still does not; section 3 "Implemented in T33"; open point on hits in section 6 updated. No parameter value changed.
- 2026-12-08: minimum dwell time (T32): `T_dwell` is now used; section 3 "Implemented in T32". No parameter value changed.
- 2026-12-08: commitment windows (T31): events that may not break a window wait in the queue while an NPC is in Attack; section 3 "Implemented in T31". Bekhan's decisions of 8 Dec: held events still expire after `T_stale`, and an alarm for a defender that is already fighting stays queued and expires. Whether a hit can interrupt an attack is still open (section 6). ALLY_DIED skips NPCs without a controller. No parameter changed.
- 2026-12-05: alarm propagation and cues (T30, sitting 2): section 3 "Implemented in T30" now also describes the group alarm (`BP_DefenderGroup`, `BPC_AlarmCues`), spot shouts, ALLY_DIED on death and the placeholder sounds [F]; the T24 "ALLY_DIED pending" note is marked as done. Log rows in `docs/eval/ai_log_format.md`.
- 2026-12-05: alarm look-around (T30, Bekhan's decision of 5 Dec): Alert ends in Search at the alarm or ally-death spot (new row `Alert_Search`), and the spot no longer becomes the NPC's post; after the search the NPC returns to its home state. Search time is `T_search` plus a random 0 to 2 s (8 to 10 s) for both searches. A re-sighting from Search shouts like a first sighting. Section 3 "Implemented in T30 (look-around)".
- 2026-12-03: combat feel (tasks A to D): calm circling (T29a), attack bursts with lease renewal (T28a, T28b), irregular ring with a 10 m fight stage (T29b), engaged defender (T28c), committed attacks (T31, done early) and the attack queue with early approach; section 3 "Implemented in T28a to T31"; `EngageRadius` 500 to 1000 cm and `CircleRadiusMax` 450 to 750 cm; 16 new parameters (section 4). Start values, not results.
- 2026-12-02: wait/circle state (T29), section 3 "Implemented in T29"; T27 and T28 "until T29" notes marked as replaced; five circle parameters (section 4).
- 2026-12-01: attack tokens with leases (T28), section 3 "Implemented in T28".
- 2026-12-01: NPC attack, hits, stagger and death through the arbiter (T27). Extra parameters `AttackCooldown` and `StaggerTime` (section 4). Missing T20 notes added (section 3) and `R_search` listed (section 4).
- 2026-11-30: weapon trace, damage and death (T24).
- 2026-11-29: defender states part 1 and transition guard (T19). Investigate can now return to Hold post (new row `Investigate_HoldPost`); `T_investigate` meaning updated to match. `R_alarm` for ALARM is to be confirmed.
- 2026-11-26: event arbiter v1 (T18).
- 2026-11-25: AI event log format (T21), see docs/eval/ai_log_format.md.
- 2026-11-23: start values and data tables (T17).
- 2026-11-22: Split "Patrol / hold post" into Patrol and Hold post, and gave Regroup its own row (decision by Bekhan, T15). This differs from the proposal table, which combines them.
- 2026-11-22: v1 created from the signed proposal.

---

## 1. NPC states and transition conditions

Defender and ally roles. `T_`, `R_`, `K` and `H_` are named parameters, tuned in pilot runs and frozen before testing.

| State | Entered when | Left when (next state) |
|---|---|---|
| Patrol | Default for NPCs with a patrol route; search timed out | Noise heard (Investigate); alarm (Alert); enemy seen (Chase) |
| Hold post | Default for NPCs with an assigned post; search timed out (NPC with a post); fall-back point reached; regroup finished | Noise heard (Investigate); alarm (Alert); enemy seen (Chase) |
| Investigate | Hearing stimulus and no enemy in sight | Enemy seen (Chase); alarm (Alert); nothing found within `T_investigate` (Patrol, or Hold post for an NPC with a post) |
| Alert | Alarm event or ally death within `R_alarm` | Enemy seen (Chase); alarm or ally-death spot reached (Search) |
| Chase | Valid enemy perceived by sight; target out of sight during Wait/circle | Within engage radius and target in sight: token held (Attack) or not (Wait/circle); sight lost longer than `T_lose` (Search); target invalid and no other valid target (Search, T35) |
| Wait / circle | Within engage radius, target in sight, without a token | Token granted while the target is in sight (Attack); target leaves radius (Chase); target out of sight for `T_dwell` (Chase, `sight_blocked`); target invalid: another valid target (Chase, T35) or none (Search, T35); outnumbered (Fall back) |
| Attack | Attack token granted | Attack finished or interrupted; token released (Wait/circle) |
| Search | Sight lost longer than `T_lose`; alarm or ally-death spot reached (from Alert) | Enemy re-sighted (Chase); `T_search` expires (Patrol, or Hold post for an NPC with a post) |
| Fall back | Local enemy-to-ally ratio above `K`, or health below `H_low` | No longer outnumbered (Chase); fall-back point reached (Hold post) |
| Follow objective (allies) | Objective set by game flow (gate opens, squad split) | Enemy seen (Chase); objective reached (Regroup) |
| Regroup (allies) | Objective reached | Enemy seen (Chase); squad gathered at the regroup point (Hold post). "Gathered" is defined in T49 |
| Dead | Health reaches zero | Final; token and reservations released |

## 2. Event priorities and arbitration rules

| Priority | Event class | Arbitration rule |
|---|---|---|
| 1 (highest) | Death, stagger or hit reaction | Always pre-empts; the current action is aborted through the recovery protocol |
| 2 | Direct threat (attacked, enemy within melee range) | Pre-empts levels 3–6 unless the NPC is inside a commitment window |
| 3 | Enemy sighted; current target invalid (dead, replaced, unreachable) | Re-target or re-evaluate; an invalid target ends the current action at the end of its commitment window |
| 4 | Group and objective events (alarm, ally death, gate opened, squad order) | Update shared knowledge; change state only if the NPC is not engaged with a valid target |
| 5 | Noise heard | Acted on only if no event of priority 1–4 is active |
| 6 (lowest) | Routine (patrol timer, periodic re-evaluation) | Runs only when nothing else is active |

## 3. Rules

- **Commitment windows:** an attack swing or parry can be interrupted only by priority 1; other events are queued and evaluated when the window ends.
- **Hysteresis:** a state is held for at least a minimum dwell time (`T_dwell`) before switching to an event of equal or lower priority.
- **Ties and staleness:** equal priorities are resolved by the most recent, then the nearest, source; queued events older than a staleness limit (`T_stale`) are discarded.
  Implemented in T18: an event that ties on time and distance with another is decided by posting order. Staleness is measured from the moment the event is posted and applies to queued events only; the active event is kept until it is replaced or cleared. Pre-empted events are discarded.
- **Implemented in T19 (states Patrol, Hold post, Investigate, Alert):**
  - All state changes go through `SetAIState` on the controller. Its guard is `DT_AllowedTransitions`; a refused change is logged as `ILLEGAL_TRANSITION` and leaves state, timer and Blackboard unchanged.
  - The spawn state is Patrol for an NPC with a patrol route, otherwise Hold post (the NPC's placement location and rotation are its post). It is logged as `STATE_INIT`.
  - `R_alarm` applies to both ALARM and ALLY_DIED. **To be confirmed** (open question 3 in the T19 plan): T19 is built this way, but the decision is not yet confirmed.
  - The priority 4 rule "change state only if the NPC is not engaged with a valid target" is checked in the state logic, not in the arbiter.
  - A state clears its event only after it has changed state. Events the states do not handle yet stay active and are logged once as a `NOTE`.
  - The arbiter's `PostEvent` decides "accepted" with an `IsPending` check, so an event accepted and cleared in the same evaluation is not also logged as queued.
- **Implemented in T24 (weapon trace, damage and death):**
  - Damage goes through the engine's **Apply Damage** / **Event AnyDamage** into `BPC_Health` (`ReceiveDamage`), which logs `DAMAGE` and, at zero health, `DEATH` (see `docs/eval/ai_log_format.md`).
  - `BPC_MeleeTrace` runs a sphere trace that follows a bone or socket of the weapon while the `ANS_WeaponTrace` notify state is active. Each actor is hit at most once per swing, and only enemies (`IsEnemy`) are damaged.
  - Dead in T24: `SetAIState(Dead)`, stop movement and the behavior tree, reset the arbiter (`EVENT_CLEARED` with `reset;reason=dead`), and no more perception.
  - `HIT` is not posted yet; that comes in T27.
  - Posting `ALLY_DIED` on death to living NPCs of the same faction (filtered by `R_alarm` when it arrives) was pending here (open question 7 in the T24 plan); **done in T30** (see below).
- **Implemented in T20 (Chase and Search):**
  - ENEMY_SEEN moves Patrol, Hold post, Investigate and Alert to Chase (`enemy_seen;target=`), and Search back to Chase (`enemy_resighted;target=`). The target goes to the Blackboard key `TargetActor`.
  - Chase becomes Search when the target has been out of sight for `T_lose` (`sight_lost`). The check runs 0.2 s after a SIGHT_LOST of the target (`CheckTargetSight`), so the change comes about `T_lose` + 0.2 s after the loss. If another enemy is in sight at that moment, ENEMY_SEEN is posted for it instead (`retarget`).
  - Search visits random reachable points within `R_search` of the last known location (since T37 from the NPC's seeded stream, see "Harness (T37)") and returns to the home state after `T_search` (`search_timeout`; since T30 plus 0 to 2 s); the ENEMY_SEEN of the chase is then cleared (`search_done`).
  - One `HasSight` flag per NPC; a sighting of a non-target while the target is still seen does not change the target. T35 did not add per-target sight: the target changes only when the target watchdog finds it invalid (see "Implemented in T35").
- **Implemented in T30 (alarm propagation and cues):**
  - Group: each defender has a group (`BP_DefenderGroup`, in `Lvl_Core_Test` group `G1` with D01 to D05). The group holds the alarm claim (`ClaimAlarm`, see the dedupe below) and the alarm sounds.
  - Spotting: `BPC_AlarmCues` reacts when its NPC changes to Chase with a reason starting with `enemy_`. It tries to raise the group alarm (`TryAlarm`): if the group accepts the claim, the group plays its alarm sound at the raiser, the raiser reports a hearing noise with tag `Alarm` and range `R_alarm`, and `ALARM_RAISED` is logged. The NPC then shouts (`ShoutSpot`): shout sound, a marker over its head (`!!` if it raised the alarm, `!` if not) and a `SHOUT` row.
  - Hearing: an NPC that hears the `Alarm` noise calls `AlarmHeard` (see "Alarm goal" below), which posts ALARM or, for a searcher, ENEMY_SEEN. ALARM is filtered by `R_alarm` and the engaged rule as in T19.
  - Ally death: when an NPC changes to Dead, `BPC_AlarmCues.PostAllyDied` posts ALLY_DIED (source = the dead NPC, location = its position) to every living NPC of the same faction (not for faction `Civilian` or `None`; since 8 Dec 2026 also not to an NPC without a controller, such as the test dummy). Each receiver filters it by `R_alarm`. Open question 3 (whether `R_alarm` applies to ALLY_DIED) is still to be confirmed.
  - Test key C (`Lvl_Core_Test`): D02 raises the group alarm (`why=test`), shouts `!!` and gets ALARM itself (`self;why=test`), so D02 also runs Alert and the look-around.
  - Sounds: the horn and drum (group) and the shout (NPC) are placeholder sounds made in this project by `tools/audio/make_placeholder_sounds.py` (synthesised, no third-party material; `asset_register.csv` rows A04 to A06). They are generic stand-ins [F], not a claim about the instruments or calls used in 840 (open question Q14), and are replaced in the audio pass (T88). Attenuation: `SA_Alarm` (inner radius 500 cm, falloff 2500 cm) and `SA_Shout` (200 cm, 1300 cm). The log writes `sound=no` when no sound is set.
- **Implemented in T30 (look-around after an alarm or ally death):**
  - When an NPC in Alert reaches the event spot (`OnStateActionDone`), it goes Alert > Search (`spot_reached`) with the search centre at its own location. Search then works as in T20: random reachable points within `R_search` (seeded since T37), then the home state (`search_timeout`), and the ALARM or ALLY_DIED event is cleared (`search_done`).
  - The spot no longer becomes the NPC's post, so an NPC with a post walks back to its own post and a patrolling NPC goes on with its route from the nearest point.
  - If the Alert > Search change is refused, the old T19 behaviour runs (the spot becomes the post, Hold post `position_reached`, `alert_done`).
  - Search lasts `T_search` plus a random 0 to 2 s (8 to 10 s with `T_search` 8.0), after an alarm and after losing a target. Since T37 the random part is drawn from the NPC's seeded stream.
  - Fix (5 Dec): the `T_lose` timer started only when sight was lost while in Chase, and every state change clears the timer, so an NPC that lost the target in WaitCircle or Attack and then went to Chase stayed in Chase for ever. `SetAIState` now calls `StartLoseTimerIfUnseen`: on entering Chase without sight of the target (`HasSight` false), the `T_lose` timer starts, so Chase > Search follows `T_lose` after entering Chase.
  - Alarm dedupe (5 Dec, Bekhan's decision; replaces a 15 s cooldown tried the same day): every new spotting raises the group alarm. `BP_DefenderGroup.ClaimAlarm` blocks further claims only for `AlarmDedupe` (1.5 s, per group, instance-editable), so several defenders spotting in the same moment give one alarm. `ALARM_RAISED` detail ends with `dedupe=`.
  - Alarm goal (5 Dec, Bekhan's request): when the raiser has a target, `AlarmHeard` uses the target's position at the alarm moment (the player's last seen position) instead of the raiser's position. A listener in Patrol, Hold post or Investigate gets ALARM with that location (`heard;tag=Alarm;goal=target`), so Alert runs there and the 8 to 10 s search happens there. A listener in Search joins the raiser's chase: it gets ENEMY_SEEN for the raiser's `TargetActor` (`ally_spotted;by=`) and its `LastKnownLocation` is set to the target's position, so Search > Chase (`enemy_resighted`), and if it does not see the target within `T_lose`, Chase > Search searches around that position. With no raiser target (key C test) the goal stays the raiser's position. Engaged NPCs still clear the alarm (`engaged`), and any own sighting still pre-empts ALARM by priority, so a defender on its way that sees another enemy chases that one. The checker treats an ally_spotted chase like an attacked chase for `T_lose` (timed from entering Chase).
  - `BPC_AlarmCues` shouts on any change to Chase whose reason starts with `enemy_` (`enemy_seen` or `enemy_resighted`), so a re-sighting during a search also shows "!" (or raises the group alarm if none is raised yet).
- **Implemented in T27 (attack, hits, stagger, death through the arbiter):**
  - **Attack without tokens until T28:** an NPC in Chase attacks when the target is within `AttackRange`, alive, the NPC is not staggered and `AttackCooldown` has passed. A 0.1 s check posts ENEMY_IN_MELEE once when the target enters `AttackRange`. Chase walks up to melee distance (Move To radius 50, temporary until T29). With several defenders all of them attack at once until T28 adds tokens. (Replaced in T28 and T29.)
  - **Cooldown in WaitCircle until T29:** after a swing (or an interrupted swing) the NPC goes Attack > WaitCircle, stands and faces the target, and goes back to Attack after `AttackCooldown` if the target is still in range, or to Chase if it has left. (Replaced in T29: the NPC circles.)
  - **No attacks on a dead target:** `CanAttack` is false when the target's `BPC_Health` is dead. Full target validity and re-targeting: done in T35 (see "Implemented in T35").
  - **HIT vs STAGGERED:** one event per non-lethal hit: STAGGERED if the NPC was in Attack (the hit interrupts its swing), otherwise HIT. Both play the hit reaction, stop movement, and block attacks for `StaggerTime`; the event is cleared when the stagger ends.
  - **ATTACKED queued behind the hit:** ATTACKED (priority 2) is posted after the HIT/STAGGERED (priority 1) and waits in the queue until the stagger ends (`T_stale` is longer than `StaggerTime`). An NPC that is not engaged then goes to Chase towards the attacker (`attacked;by=`); if it never sees the attacker, Chase becomes Search after `T_lose`. An engaged NPC clears it (`engaged`).
  - **DIED through the arbiter:** on death `BPC_Health.OnDeath` posts DIED (priority 1, always wins); its handler calls `HandleDeath`. If the arbiter refused DIED, `HandleDeath` is called directly (death never waits). A lethal hit posts only DIED. `HandleDeath` also stops the stagger and melee-check timers, clears the stagger flag and focus. The dead body's capsule (from the death montage) and its ragdoll mesh ignore pawns.
  - The NPCs have no `AIPerceptionStimuliSource` component; they are sight sources through the engine's automatic pawn registration, so a dead NPC is not unregistered. Answered in T35 without a stimuli source: with `UseTargetWatchdog` on, a sighting of a dead (or non-enemy) actor is ignored (`NOTE ignored_invalid`), see "Implemented in T35".
  - Hit reaction animation: a generic stand-in from the template's Rifle set [F].
- **Implemented in T28 (attack tokens with leases):**
  - **Tokens per target:** every possible target (the player, and `BP_NPCBase` with its children) has a `BPC_AttackTokens` component. Its number of tokens is `MaxAttackers` from the `DT_AIParams` row named by the component's `ParamsRole` (default `Defender` for every target for now; the player has no row of its own). An NPC enters Attack only with a token on its target.
  - **Where the decision is made:** still at `AttackRange` through ENEMY_IN_MELEE (T27), not at `EngageRadius` as in section 1. Moving the decision out to `EngageRadius` is T29. (Replaced in T29.)
  - **First come, first served:** a refused NPC joins the target's queue. A free token goes only to the first NPCs in the queue ("ahead < free"), so an NPC that just released cannot win the token back ahead of one that has been waiting.
  - **Leases:** each token has a lease of `T_lease`. Leases are checked when anyone asks for a token on that target; a lease older than `T_lease`, or a holder that is invalid or dead, is taken back (`TOKEN_EXPIRED`).
  - **Queue timeout:** a waiting NPC that has not asked again for `T_lease` seconds loses its place silently (reuses `T_lease`, no new parameter).
  - **Release:** on the end of a swing and on an interrupted swing (`OnAttackDone`, before Attack > WaitCircle), on the holder's death (`HandleDeath`), and for all holders when the target dies (the queue is emptied too). An NPC that dies also leaves the queue. (In T28 an NPC that left WaitCircle for Chase also left the queue; replaced in T29, see below.)
  - **`UseLeases` switch** on the component (default on). Off: no lease expiry, no dead-holder pruning and no release on the holder's death (release at the end of a swing still works). The naive version (T36) turns it off (decided, see "Versions (T36)").
  - **Waiting until T29:** NPCs without a token stand in WaitCircle facing the target at melee distance and ask again every 0.1 s (the T27 melee check); only the first refusal is logged. No `TokenRetry` parameter. Circling and keeping a distance are T29. (Replaced in T29.)
  - A token that expires while its holder is still swinging only gives a check-script warning in T28; stopping the swing belongs to T33/T34. (Since T28b every swing renews the lease, so a lease now runs out only `T_lease` after the last swing.)
- **Implemented in T29 (wait/circle):**
  - **Engage decision at `EngageRadius`:** the 0.1 s `MeleeCheck` decides in Chase when the target is alive and within `EngageRadius` and the NPC is not staggered: with `AttackCooldown` passed it asks for a token (Attack, or WaitCircle `no_token`); during the cooldown it goes to WaitCircle `cooldown` without asking. No arbiter event; ENEMY_IN_MELEE stays the "enemy within melee range" event at `AttackRange`.
  - **Leaving WaitCircle:** target outside `EngageRadius` (Chase, `target_left_range`), or a token granted after the cooldown (Attack). Waiting NPCs ask again every 0.1 s; no `TokenRetry` parameter. An NPC that drops back to Chase keeps its place in the queue; the T28 queue timeout (`T_lease`) removes it if it stops asking.
  - **Circling:** `BTT_NextCirclePoint` picks a point on a circle around the target: radius = the NPC's current distance clamped to `CircleRadiusMin`..`CircleRadiusMax`, one step of `CircleStepDeg` along the circle (radius and spacing replaced in T29b, step pattern in T29a, see below). A point is used only if a Visibility line trace from the target to it is clear, it projects onto the NavMesh, and no living NPC stands within `CircleSpacing` of it; otherwise the other direction is tried, and if that fails too the NPC stands for this round. Direction from the NPC id (odd ids counter-clockwise, even clockwise), flipped only when blocked, so runs repeat without random numbers. Move To with strafe, then Wait 0.5 s (random deviation 0).
  - **Facing:** while in WaitCircle the NPC keeps its focus on the target and walks at `CircleSpeed`; the movement settings it had at BeginPlay come back when it leaves WaitCircle (`ApplyStateMovement`, called from `SetAIState`).
  - **Local avoidance:** RVO avoidance on the NPCs' Character Movement (default radius and weight). Detour Crowd not used.
  - **Attack walks in:** with the token granted at up to `EngageRadius`, Attack first moves to the target (Move To radius 50, Time Limit 3.0 s; 2.0 s in the first T29 test runs, raised on 2 Dec 2026 because with five defenders up to 23 of 35 walk-ins failed), then swings. If the walk in fails, the token is released and the NPC goes back to WaitCircle (`approach_failed`), and `AttackCooldown` starts. The Attack state now holds the token during the walk in, so the lease must cover walk plus swing.
  - **Fall-back condition, logged only:** once per WaitCircle stay, a `NOTE` `fallback_due` when the enemy-to-ally ratio within `EngageRadius` is above `K` (the NPC counts itself as an ally) or its health fraction is below `H_low`. No state change; the Fall back state comes in T51.
  - **No EQS** for the core: circle points come from the simple maths above (decision 003, `docs/decisions/003_eqs.md`); EQS stays stretch S10.
- **Implemented in T28a to T31 and the attack queue (combat feel, 2 to 3 Dec 2026):**
  - **Calm circling (T29a):** the first move of a WaitCircle stay is a settle (the T29 step); after that the NPC holds for `CircleHoldTime` plus a fixed per-NPC offset (last digit of the NPC id mod 3, times 0.3 s) and then takes one side step of `CircleShuffleDeg`, alternating left and right. It settles again only when its place has gone bad: distance from its own preferred radius above `CircleBandTol`, another living NPC within its own spacing, or the line from the target blocked. The BT Wait after each move reads its time from the Blackboard key `CirclePause`. Leaving WaitCircle logs `settles` and `shuffles`.
  - **Irregular ring and 10 m fight stage (T29b):** `EngageRadius` is 1000 cm, so Chase becomes Wait/circle or Attack at 10 m. Each NPC gets its own preferred radius inside `CircleRadiusMin`..`CircleRadiusMax` from `CircleRadiusPattern` (by NPC id) plus a fixed offset of up to `CircleRadiusJitter` that changes each stay, its own spacing (`CircleSpacing` plus `CircleSpacingExtra` by id) and a preferred side relative to where the target faces (`CircleBearingPattern`), used only when it is within 90 degrees of where the NPC stands. No random numbers. Leaving WaitCircle logs `prefr` and `bear`.
  - **Attack bursts (T28a):** one token now covers a burst of 1 to 3 swings. The length comes from `BurstPattern` (values separated by `|`), indexed by the NPC id number plus the attacks it has made. Between swings the NPC waits `BurstGap`; if the target is between `AttackRange` and `AttackRange` + `BurstReach` it first steps towards it for up to 0.6 s. A burst ends when it is done, the target is out of reach or dead, the NPC lost its token, or it was interrupted. The whole burst runs inside `BTT_MeleeAttack`; the release reason carries `hits`, `burst`, `end` and `extra`.
  - **Lease renewal (T28b):** every swing renews the holder's lease (`TOKEN_RENEWED`), so `T_lease` means "time since the last swing", not the whole hold. A stuck or dead holder still loses the token after `T_lease`. `held` on `TOKEN_RELEASED` counts from the last grant or renewal.
  - **Engaged defender (T28c):** a hit by the player (since T38 also by an attacker whose id is `Player`, which is the player stand-in of the harness; `BP_AIC_Base.MarkEngagedBy`) marks that NPC as engaged for `EngageTime`, refreshed by each hit up to `EngageMax` from the first hit. One engaged NPC per target (the latest hit). The engaged NPC goes to the front of the queue (`prio=engaged`); nobody's token is taken away. If its burst ends normally while engaged it may do `EngageExtraBursts` more bursts in the same Attack (`TOKEN_RENEWED reason=engaged_extra`). Engagement ends on time-out, `EngageMax`, death, distance above `EngageRadius` or a hit on another NPC (`ENGAGE_END`). `UseEngagePriority` on `BPC_AttackTokens` (default on) is off in the Naive and Baseline versions (T36, see "Versions (T36)").
  - **Committed attacks (T31, done early):** from the token grant to the end of the burst (walk-in included) the attack is a commitment window. A hit on an NPC in Attack still does damage but only posts `HIT`, which is cleared at once (`EVENT_CLEARED reason=committed`): no stagger, no hit-react montage, no release. Death, a dead target and the lease watchdog still end the burst. NPCs that are not attacking still stagger. A flinch animation that does not stop the swing is left for later (needs an upper-body slot). Whether this matches FR6 and scenario 4 of the signed proposal is to be checked by Bekhan.
  - **Attack queue (with the queue changes of 3 Dec 2026):** the waiting order is the engaged NPC first, then first-come; dead or gone NPCs and NPCs still in their `AttackCooldown` are skipped, so place 1 is the next to attack. Places 1 to `ReadyCount` move in to about `CircleRadiusMin` (plus a fixed 0 to 60 cm by id) before their turn, each starting after `ReadyDelay` times its place plus a fixed per-NPC offset, at `CircleSpeed` times its `ReadySpeedPattern` value, so they do not move together. A place change is logged as `QUEUE_POS`. For testing, the place number is drawn above each waiting NPC (`ShowQueueNumbers` on `BP_AIC_Base`); the old token debug text is off.
- **Implemented in T31 (commitment windows, 8 Dec 2026):**
  - The window is the Attack state, from the token grant to the end of the burst, walk-in included (decided 3 Dec). `SetAIState` opens and closes it (`UpdateCommitment`), so it closes however the NPC leaves Attack. No parry window exists yet, because NPCs do not parry.
  - While the window is open (`Committed` on `BPC_EventArbiter`), only events with `CanBreakCommitment` true in `DT_EventPriority` (DIED, STAGGERED, HIT) can be accepted. All others wait (`EVENT_QUEUED rule=commitment`). Before T31 the arbiter did not read this column.
  - When the window closes, the queue is evaluated once with the normal rules (priority, most recent, nearest). On death the arbiter is reset and the queue is dropped.
  - Staleness also runs during a window (Bekhan, 8 Dec): an event older than `T_stale` is discarded, even if the window is still open. Because a sighting can expire this way, the NPC checks its sight of the target again 0.2 s after the window (`CheckTargetSight`).
  - An ALARM for a defender that is already fighting loses to its active ENEMY_SEEN and expires in the queue (`EVENT_EXPIRED`); this is the normal priority rule (Bekhan, 8 Dec). `EVENT_CLEARED reason=engaged` still appears when the alarm is accepted because no stronger event is active.
  - A HIT is accepted in a window but cleared at once (`committed`, see "Committed attacks" above), so until T33 only death interrupted an attack through an event. Since T33 STAGGERED does too (see "Implemented in T33").
  - Test key M (`Lvl_Core_Test`): posts ALARM and ENEMY_SEEN (`test_M`) to every NPC in Attack.

- **Implemented in T32 (minimum dwell time, 8 Dec 2026):**
  - The priority of a state is the priority of the event that was active when the state was entered (the `priority` of its `STATE_CHANGE` row), or 6 (routine) if there was none (`StatePriority` on `BP_AIC_Base`).
  - For `T_dwell` after a state change, the arbiter holds events of equal or lower priority (`EVENT_QUEUED rule=dwell`). When the time is over, the queue is evaluated once with the normal rules. A higher-priority event is accepted at once. DIED, STAGGERED and HIT (`CanBreakCommitment` true) are never held. Staleness (`T_stale`) also runs while an event is held.
  - Changes made without a new event wait for `T_dwell` too (`DwellDone`): Chase to Attack or Wait/circle at the engage radius, Wait/circle to Chase, Wait/circle to Attack, and Alert to Search at the alarm spot. ENEMY_IN_MELEE (priority 2) can still turn a Chase entered with priority 3 into Attack at once.
  - No dwell time applies to leaving Attack (the commitment window governs it), to Dead, and to the state at spawn. When an attack ends, the queue is evaluated before the dwell time of the next state starts, as in T31.
  - Effect on the fight: a defender that has just spotted an enemy inside the engage radius starts its attack or its waiting up to `T_dwell` later than before.
  - Limit: a target that stays on the engage radius can still cause changes between Chase and Wait/circle, but not faster than `T_dwell`. A distance margin is not built.
  - `T_dwell` = 0 switches the rule off.
  - Test key R (`Lvl_Core_Test`): posts NOISE, NOISE, ALARM, ALARM (`test_R1` to `test_R4`) to D02, 0.1 s apart.

- **Recovery protocol for interrupted actions:**
  1. Cancel the move request.
  2. Blend out the montage.
  3. Release the attack token and reservations.
  4. Clear action-specific Blackboard data.
  5. Log the interruption.
  6. Re-evaluate from the top.
- **Implemented in T33 (recovery protocol, 8 Dec 2026):**
  - **Which hit interrupts:** only a hit with damage type `DMG_Stagger` posts STAGGERED, in any state. Every other non-lethal hit posts HIT, which an attacking NPC clears at once (`committed`, T31) and which staggers an NPC that is not attacking, as before. (Replaces the T27 rule "STAGGERED if the NPC was in Attack".)
  - **Who deals stagger hits:** `StaggerHit` on `BPC_MeleeTrace` turns the weapon's hits into stagger hits. It is off by default for the player and the NPCs, so in normal play nothing staggers an attacker yet. T60 (player combo) is meant to switch it on for the last hit of the combo.
  - **The protocol** is one function, `RunRecovery` on `BP_AIC_Base`, called on every accepted HIT or STAGGERED that staggers the NPC and on death: stop the move; blend out the attack montage and switch the weapon trace off; if the NPC was in Attack, release the token, start `AttackCooldown` and go to Wait/circle (`OnAttackDone`, `attack_interrupted`); clear the burst variables and the Blackboard keys `CirclePoint`, `CirclePause` and `CircleMoveKind` (`ClearActionData`); log `RECOVERY_START`.
  - **Re-evaluate:** after `StaggerTime` the stagger ends (`RECOVERY_END`), the event is cleared and the arbiter evaluates its queue. A second stagger during a recovery restarts `StaggerTime`.
  - **Death** runs the same protocol, but the token is released by `HolderDied` as before (it respects `UseLeases`), and there is no `RECOVERY_END`.
  - An NPC that is hit while it waits keeps its place in the attack queue. There are no other reservations yet.
  - `ClearActionData` also runs when an attack starts, so an interrupted walk-in does not report the swings of the attack before it.
  - Test keys (`Lvl_Core_Test`): F deals a stagger hit (25) to every NPC in Attack; E switches `StaggerHit` on the player's weapon on and off.
- **Implemented in T34 (stuck navigation watchdog, 9 Dec 2026):**
  - **Where:** component `BPC_StuckWatchdog` on `BP_AIC_Base`, checked every 0.25 s. The destination comes from `GetMoveGoal` on the controller: Patrol the patrol point, Hold post the post, Investigate and Alert the event spot, Chase the target (or the last known location without sight), Search the search point. Attack, Wait/circle, Dead and a stagger are not watched this way (see "Blocked walk-in" below for Attack and Wait/circle).
  - **Progress:** the NPC makes progress if it comes `StuckMinProgress` closer to the destination or moves `StuckMinMove` from where the check window started. Within `StuckArriveTol` of the destination it has arrived (standing at a post is not stuck). A new destination (more than 1 m away from the old one, not for a moving Chase target) or a state change starts a new window and closes any open incident. Exception (12 Dec 2026): if the destination changes less than `T_stuck` after the watchdog's own last stage, the incident stays open with its stage (`NOTE stuck_goal_kept`). This covers Patrol and Search, whose Behavior Tree branch picks the next point after the stage 1 repath; without it they never got past stage 1.
  - **Stages:** no progress for `T_stuck` opens an incident. Stage 1: `STUCK stage=1 action=repath`, the move is stopped and the Behavior Tree asks for it again. Another `T_stuck` without progress, stage 2: an alternative point at `StuckAltRadius` around the destination (8 directions, starting angle fixed by NPC id) that is on the NavMesh and has a full path; the NPC walks there through the Blackboard key `DetourPoint` (Behavior Tree branch "Detour", 3 s time limit). Reaching it counts as reaching the destination for Patrol, Search, Investigate and Alert; otherwise the watch starts again. No point found (`after=alt_none`), a failed detour (`after=detour_failed`) or another `T_stuck` gives stage 3.
  - **Stage 3, navigation fall back (decision of 9 Dec 2026, not the T51 FallBack state):** Chase gives up to Search at the last known location (`stuck_fallback`); Search and Investigate return to the home state (Patrol at the nearest point); Alert goes to Hold post with the post at the current spot; Hold post takes the current spot as its post; Patrol skips to the next point.
  - **Blocked walk-in (T34b, 12 Dec 2026):** the walk-in of an attack has its own 3 s limit (`approach_failed`, T29), after which the NPC hands the token back and waits in Wait/circle. Without more, an NPC whose walk-in is blocked repeats this forever. The watchdog counts `approach_failed` in a row per NPC; a finished swing or a state other than Attack and Wait/circle starts the count again, and so does a fail more than `StuckMinMove` away from the previous one. After the second fail in a row it takes over (`STUCK ... src=approach_failed;fails=2`): stage 2 is a detour to a point at `StuckAltRadius` around the target (same method as Chase); a failed detour or no point gives stage 3 `action=chase`: Wait/circle > Chase (`stuck_fallback`), where the normal Chase stages go on and can end in Search. From the takeover until the NPC is at least `StuckMinProgress` closer to the target (`NOTE engage_unblocked`), or the state is something other than Chase, Attack or Wait/circle, the NPC asks for no token and does not engage from Chase, so it cannot walk straight back into the same wall. A reached detour ends the incident (`alt_reached`) and the NPC fights normally. The takeover happens only between attacks, so a committed swing (T31) is never cut; the Wait/circle > Chase change does not wait for `T_dwell` (T32), it is a stage 3 fall back like the others.
  - **Switch:** `UseStuckRecovery` on `BPC_StuckWatchdog` (instance editable, on by default). Off: the watchdog only logs `STUCK stage=1 action=none` every `T_stuck` and does nothing (baseline and naive versions).
  - Log rows `STUCK` and `STUCK_END`, see `docs/eval/ai_log_format.md`.
  - Test level `Lvl_Core_Test`: two `BP_TestBlocker` walls (6 m long, 1 m high) that do not change the NavMesh, `Blocker_Patrol` on D01's route and `Blocker_Chase` 15 m in front of D02. They start hidden and without collision; key Q switches both on and off (K was already used).
- **Implemented in T35 (target watchdog and re-targeting, 13 Dec 2026):**
  - **Validity:** `IsValidTarget(Actor)` on `BP_AIC_Base` gives valid, or invalid with a reason: `gone` (no actor, for example a destroyed pawn), `not_enemy` (`IsEnemy` false) or `dead` (its `BPC_Health` is dead). A fourth reason, `unreachable`, comes from the path check below.
  - **Where:** component `BPC_TargetWatchdog` on `BP_AIC_Base`, checked every 0.25 s while the NPC is in Chase, Wait/circle or Attack. An invalid target opens an incident: `INVALID_TARGET` (why, state, action) and, with the watchdog on, event TARGET_INVALID (priority 3) posted to the NPC's own arbiter. While the incident is open and the event is neither active nor waiting, it is posted again, at most every 0.5 s (for example after an attack ends). Leaving the fight closes the incident (`cleared`), and so does the NPC's death, which also stops the watch.
  - **Unreachable (pick Q2):** every fourth check (once a second) in Chase, Wait/circle and (since the T35 fix) Attack with a valid target, the NPC asks for a path to the target (Find Path to Location Synchronously). Reachable: a full path, or a partial path whose last point is within `AttackRange` (3D) of the target. Unreachable for `T_unreach` without a break opens an incident with `why=unreachable;for=<s>` (the first unreachable check starts the time, so it can be up to 1 s later); reachable again before the event is handled closes it as `kept`. An actor dropped as unreachable is remembered: its sightings are ignored (`NOTE ignored_invalid;why=unreachable`) unless it is reachable at that moment.
  - **Handling (`HandleTargetInvalid`):** in Attack the event is cleared (`committed`) and the swing is not cut; the watchdog posts again after the attack. Outside Chase, Wait/circle and Attack it is cleared (`no_target`). If the old target is valid again it is cleared (`target_valid`, incident `kept`). Otherwise the NPC takes the nearest actor it currently sees that is a valid enemy, is not the old target and is not a dropped-unreachable actor (after `why=unreachable` it must also be reachable). Found: the NPC hands back its token on the old target (`target_invalid`), drops its token request, sets `TargetActor`, last known location and sight, and Wait/circle goes to Chase (`retarget;target=<id>;from=<id>;why=<why>`); Chase stays Chase; `RETARGET action=retarget`; the event is cleared `retargeted`. None found: the NPC hands back its token, clears its target and goes to Search at the target's last known location (`target_invalid;why=<why>`), for `T_search` plus a random 0 to 2 s (drawn from the NPC's seeded stream since T37) as after a lost target; if that change is refused it goes to Chase (fall back) and the `T_lose` timer sends it to Search; `RETARGET action=search`; the event is cleared `target_invalid`. `RETARGET` always comes before `EVENT_CLEARED`.
  - **Perception (pick Q1):** with the watchdog on, a sighting of an actor that is not a valid target is ignored (no ENEMY_SEEN), with one `NOTE ignored_invalid;why=<why>` per actor, and an ENEMY_SEEN whose source is no longer valid is cleared `ignored_invalid` (for example one shared by an ally). With the watchdog off, sightings work as before T35.
  - **Replaced player (pick Q3):** when the player's pawn is destroyed and a new one spawned, the old target is `gone`; the new pawn is a new actor and is found by perception like any other.
  - **In every version (not switched):** `BPC_AttackTokens` releases all holders (`TOKEN_RELEASED reason=target_gone`) and empties its queue when its owner is destroyed (End Play, reason Destroyed); an attack burst whose target is gone ends with `end=target_gone`, and `BTT_MeleeAttack` starts no swing without a target (it ends the burst instead).
  - **Switch:** `UseTargetWatchdog` on `BPC_TargetWatchdog` (instance editable, on by default), set from the version flags (Naive and Baseline off). Off: the watchdog only writes `INVALID_TARGET ... action=none` once per incident and does nothing else (no event, no re-targeting, sightings not filtered).
  - **T35 fix (13 Dec 2026, after Bekhan's four test runs):**
    - *Attack on a dead or gone target (every version):* `BTT_MeleeAttack` starts a swing only while `IsTargetAlive` is true; otherwise the burst ends (`end=target_dead` or `target_gone`) through the normal Attack > Wait/circle path. A swing already playing finishes. The commitment rule is unchanged: TARGET_INVALID does not break an attack, the attack itself ends because it has no live target, and the queued event is then taken at once.
    - *Walk-in (watchdog on):* while the NPC walks in to its target (Attack before the first swing, new flag `InBurst` on `BP_AIC_Base`, set by `SetupBurst`, cleared by `OnAttackDone`/`AbortAttack` and by the watchdog outside Attack) and its incident is open, the watchdog ends the attack with `AbortAttack` reason `target_dead`, `target_gone` or `target_unreachable` (token released, Attack > Wait/circle, `AttackCooldown`); the TARGET_INVALID event then takes it to Search. `target_unreachable` is not a blocked walk-in for the stuck watchdog (only `approach_failed` counts there).
    - *Unreachable (watchdog on):* the once-a-second path check now also runs in Attack (before, an unreachable incident was closed as `kept` when the NPC entered Attack). `BPC_TargetWatchdog.TgtUnreach` is true while the target has been unreachable for `T_unreach` or was dropped as unreachable; `MeleeCheck` then does not count the target as within engage radius, so the NPC asks for no token until a path check finds it reachable again; in Wait/circle it also does not go to Chase (`target_left_range`) for it, and waits for the watchdog's TARGET_INVALID. Each NPC has its own `T_unreach` timer, so an NPC whose timer has not run out can still be granted a token and then ends its walk-in with `target_unreachable`.
    - *Wait/circle (watchdog on):* no Wait/circle > Chase `target_left_range` for a dead or gone target; the watchdog's TARGET_INVALID decides (re-target or Search). Off: as before.
    - *Replaced player (every version):* `BPC_AttackTokens` End Play (Destroyed) also ends the owner's engagement, `ENGAGE_END reason=target_gone`.
    - *Ids:* `BFL_AI.GetNPCId` checks Is Valid first and returns `None` for a missing or destroyed actor (no Blueprint Runtime Error). `BPC_EventArbiter.ExpireStale` also drops a queued ENEMY_SEEN whose source was destroyed (`EVENT_EXPIRED why=source_gone`), so a sighting of the replaced pawn cannot start a Chase with no target; `GetFaction` and `IsValidTarget` check Is Valid too. TARGET_INVALID for a gone target is posted with no source (target_id `None`) and the old target's id in the detail (`tgt=<id>`), because the arbiter takes an actor as source.
  - Log rows `INVALID_TARGET` and `RETARGET`, see `docs/eval/ai_log_format.md`.
  - Test level `Lvl_Core_Test`: `Platform_Unreach`, an engine cube 4 x 4 x 2 m at about 12 m from D02's post that cuts a hole in the NavMesh, with a Target Point `PlatformTop` (tag `PlatformTop`) on top. Key 1 replaces the player (destroys the pawn, Game Mode Restart Player); key 2 puts the player on `PlatformTop` (+100 cm). J and I were already used.
- **Watchdogs:**
  - No progress towards the destination for `T_stuck` triggers repath, then an alternative destination, then fall back (T34, see above).
  - Attack-token leases expire after `T_lease` or on the holder's death.
  - Target validity is checked every 0.25 s in Chase, Wait/circle and Attack, and an unreachable target counts as invalid after `T_unreach` (T35, see above).
- **Replanning triggers:** a higher-priority event, an invalid target, a navigation failure, an objective change from game flow, a token being granted or revoked, and a low-frequency periodic re-evaluation.

### Versions (T36)

Three versions of the same AI are compared in the evaluation (FR6). The version is `AIVersion` (`E_AIVersion`: Baseline, Naive, Full) on `BP_EchoesGameInstance`, default Full. Each version is one row of `DT_AIVersions` (`docs/design/Tables/DT_AIVersions.csv`, struct `S_VersionFlags`), looked up by name with `BFL_AI.GetVersionFlags`. A missing row prints a red "VERSION ERROR" and logs `NOTE version_error`; the AI then runs with every layer on.

| Flag | Switches | Baseline | Naive | Full |
|---|---|---|---|---|
| `UseArbiter` | arbitration: priority order, queueing and expiry. Off: the latest event wins at once (`EVENT_PREEMPTED rule=latest`) | off | off | on |
| `UseCommitment` | commitment windows (T31); off: a normal hit also stops a swing | off | off | on |
| `UseDwell` | minimum dwell time `T_dwell` (T32) | off | off | on |
| `UseRecovery` | recovery protocol (T33); off: `NOTE recovery_off`, no `RECOVERY_START`/`END` | off | off | on |
| `UseStuckRecovery` | stuck watchdog recovery (T34); off: `STUCK stage=1 action=none` only | off | off | on |
| `UseLeases` | token leases (T28); off: a dead holder's token is not returned | off | off | on |
| `UseEngagePriority` | engaged defender priority (T28c) | off | off | on |
| `UseTargetWatchdog` | target watchdog (T35): re-target or search on an invalid target, ignore invalid sightings; off: `INVALID_TARGET ... action=none` only | off | off | on |
| `UseScriptedTree` | run `BaselineTree` on `BP_AIC_Base` instead of the decision tree | on | off | off |

- The parameters (`DT_AIParams`) are the same in every version; only the layers change.
- Naive is the Full build with the layers above switched off as built; it has no recovery. On death the NPC still stops moving, its attack montage and its weapon trace, so a dead NPC never hits.
- Baseline is a stub until T53: `BaselineTree` is empty, so the NPCs run the decision tree with every layer off and log `NOTE baseline_stub`. Baseline logs are not used for evaluation until T53 builds the scripted tree.
- Test level `Lvl_Core_Test`: key P cycles Full > Naive > Baseline > Full and reloads the level (V was already used). The Game Mode prints "AI VERSION: <name>" in yellow for 5 s at the start of each run.
- Logs: the `version` column and file name carry the version; `RUN_START` and every `PARAMS` row carry the flags (`docs/eval/ai_log_format.md`).

- **Sight before attack (23 Dec 2026, open point from T38):**
  - **Rule:** an NPC that does not see its target does not start an attack. "Sees" means that the current target is among the actors that AI Perception (Sight) perceives now (`CanSeeTarget` in `BP_AIC_Base`). `HasSight` is not used: it also stays true for another enemy in sight.
  - **Chase:** without sight there is no token request, no Attack, no Wait/circle and no ENEMY_IN_MELEE. The NPC runs to the last known location; after `T_lose` it goes to Search (`sight_lost`). If it sees the target again, the engage decision works as before (T29).
  - **Wait/circle:** without sight the NPC does not ask for a token. When the target has been out of sight for `T_dwell`, and the NPC has been in Wait/circle for `T_dwell`, it goes to Chase (`sight_blocked`). The wait stops short breaks in sight, for example another NPC passing between them, from switching the state to and fro. `T_lose` counts from the loss of sight, not from this change. As with `target_left_range`, the NPC keeps its place in the queue until the queue timeout (T28).
  - **Precedence:** a target that is out of `EngageRadius` still gives `target_left_range`; dead, gone and unreachable targets and a blocked way stay with T34b and T35.
  - **Attack:** an attack that has started is not cut when sight is lost (commitment, T31). The rule applies again when it ends.
  - **No NPC stays in Chase without sight:** if the target is out of sight and alive and no loss timer runs, `MeleeCheck` starts `CheckTargetSight` again.
  - Same in Baseline, Naive and Full: it is basic behaviour, not one of the layers that the versions switch (T36). The `PARAMS` row ends with `sight_rule=1` in builds with this rule.

### Harness (T37)

The harness starts seeded runs, places the NPCs, times the scenario events and ends the run. It is not part of the AI: it works the same in every version and never changes a parameter. How to use it: `docs/eval/run_plan.md`. Log rows: `docs/eval/ai_log_format.md` (record `SCENARIO`, section 3.15).

- **Run options (`BP_EchoesGameInstance`):** a level opened with `?Scenario=..?Version=..?Seed=..` (and `SeedSet`, `SeedIdx`, `Run`) is a harness run; without `Scenario` it is a normal DEV run with seed 0. `ApplyRunOptions` reads the options. `BFL_AI.GetVersionFlags` calls it first, because NPCs read their version flags on possess, which can be before the log starts (otherwise a Naive run could start with Full settings).
- **Queue (`BP_EchoesGameInstance`):** `StartBatch` builds the run list from the scenarios, the seed set and the versions, writes the batch manifest and calls `NextRun`, which opens the next map with its options, or quits the game after the last run. `BP_BatchStarter` in `L_Harness_Start` calls `StartBatch`. Versions are given by name (`Baseline`, `Naive`, `Full`).
- **Scenario controller (`BP_ScenarioController`, one per scenario map):** the Game Mode calls `BeginScenario`. It checks the run (`CheckRun`), places the NPCs, draws the schedule, writes the setup row, starts the NPCs, and starts the timeout and the first event timer. An error writes `NOTE run_error` and ends the run as `aborted`.
- **Spawn zones (`BP_SpawnZone`):** a box with one NPC, a yaw range and `IsSubject`. The controller draws a point in the box (up to 5 tries to hit the NavMesh) and a yaw. The NPC has Auto Possess AI off; the controller spawns its AI controller after placing it, so its `PARAMS` row comes after the setup row.
- **Schedule:** a list of events with a kind and an earliest and latest time. The times are drawn once, sorted, and fired by a timer through the dispatcher `OnScenarioEvent(Kind, PlannedTime)`. The map reacts to it, writes the mark with `MarkScenario`, and calls `CompleteRun` when the scenario is over. Maps and events of SC1 to SC5 come in T39 and T54 to T57. Since T38 an event can have `After`, the kind of an event earlier in the list: its drawn time is then added to that event's drawn time.
- **Player stand-in (T38):** `BP_PlayerStandIn`, a child of `BP_ThirdPersonCharacter`, replaces the player's pawn in a run when `UseStandIn` is on in the scenario controller (in DEV runs only with `StandInInDev` too). NPCs treat it as the player: same id `Player`, same faction, same attack (`TryAttack`, the event the attack input also calls).
  - `BP_AIC_StandIn` moves it. It has no perception and no Behavior Tree: it plays a fixed script and does not react to the fight, except that it approaches the target of its attack.
  - Script (`StandInScript`): one step per event kind, with the action `Move`, `Stop`, `Attack` (nearest living enemy, a number of swings) or `Die`. Other kinds stay with the Level Blueprint.
  - Routes (`StandInRoutes`): each route is a list of `BP_StandInLeg` actors with the kinds `start`, `show` and `hide`. The seed draws the route and a point within `Radius` of the last point of each leg, on the NavMesh.
  - Speed: 600 cm/s, the player's speed; the NPCs move at 450 cm/s. It brakes at every point of a leg, so a leg with corner points takes longer than one with only an end point.
  - `StandInInvulnerable`: it takes no damage until its `Die` action.
- **End of a run:** `FinishRun` writes `RUN_END` once, closes the log and, in a batch, starts the next run. `MarkRunClosed` tags the Game Mode so that a late event after `RUN_END` cannot open a second log file. Closing the game window ends the run as `aborted` and stops the batch.
- **Seeded randomness (NF4), the same code in every version:**
  - Streams, from the run seed: spawn = seed x 16 + 1; schedule = seed x 16 + 2; route and points of the stand-in = seed x 16 + 3 (T38); one AI stream per NPC = seed x 1000 + role number (D 100, A 200, C 300, other 900) + the digits of the id (`BFL_AI.GetNPCStreamSeed`), logged as `stream=` in `PARAMS`. One NPC's draws never change another NPC's.
  - `BP_AIC_Base` keeps the NPC's stream (`AIStream`, set on possess) and gives random numbers only through `RandFloat` and `RandUnit`. New random choices in the AI must use these two functions.
  - Search time: the extra 0 to 2 s in `OnStateTimer`, `OnStateActionDone`, `StuckFallback` and `HandleTargetInvalid`.
  - Search points: `PickSearchPoint`, called by `AdvanceSearch`. The first point is the search centre, without a draw. Each later point is drawn evenly over the circle of radius `R_search`; it must be on the NavMesh with a full path. After 5 failed tries the NPC goes to the centre.
  - The Wait nodes of the Patrol and Search branches in `BT_Defender` have random deviation 0, so both waits are exactly 1.5 s.
  - A seed fixes the draws, not the whole fight: movement and timing still depend on the frame rate, so two runs with one seed have the same set-up but can end differently.

## 4. Parameters

Start values from issue #99, not results; tuned in T42, frozen in T76. They are copied from the Defender row of `docs/design/Tables/DT_AIParams.csv` (Ally and Commander are copies of Defender for now). The CSV is the source of truth: if the two disagree, the CSV wins.

| Parameter | Meaning | Start value | Frozen value |
|---|---|---|---|
| `T_investigate` | Time to investigate a noise before returning to the home state (Patrol, or Hold post for an NPC with a post) | 6.0 s | set in T76 |
| `R_alarm` | Radius within which an alarm or ally death triggers Alert | 3000.0 cm | set in T76 |
| `T_lose` | Time without sight before Chase becomes Search | 3.0 s | set in T76 |
| `T_search` | Time spent searching before returning to the home state; T30 adds a random 0 to 2 s on top, drawn from the NPC's seeded stream since T37 | 8.0 s | set in T76 |
| `K` | Local enemy-to-ally ratio above which the NPC falls back | 2.0 | set in T76 |
| `H_low` | Health fraction below which the NPC falls back | 0.25 | set in T76 |
| `T_dwell` | Minimum time in a state (hysteresis) | 0.5 s | set in T76 |
| `T_stale` | Age after which a queued event is discarded | 2.0 s | set in T76 |
| `T_stuck` | Time without navigation progress before the stuck watchdog fires | 3.0 s | set in T76 |
| `T_lease` | Attack-token lease length | 4.0 s | set in T76 |
| Engage radius (`EngageRadius`) | Distance at which Chase becomes Attack or Wait/circle (500 cm until T29b) | 1000.0 cm | set in T76 |
| Attack range (`AttackRange`) | Distance at which an attack can be made | 180.0 cm | set in T76 |
| Reaction limit (`ReactionLimit`) | Maximum time from first sight to Chase (scenario 1). An evaluation limit, not an AI parameter: defined in T40 in `docs/eval/scoring_limits.csv`, read only by the scoring script; the `DT_AIParams` column stays 0 and unused | value chosen before T42 from the written derivation | set in T76 |
| Fairness limit (`FairnessLimit`) | Maximum time a waiting NPC waits for a token (scenario 5). An evaluation limit, not an AI parameter: defined in T40 in `docs/eval/scoring_limits.csv`, read only by the scoring script; the `DT_AIParams` column stays 0 and unused | value chosen before T42 from the written derivation | set in T76 |
| Max simultaneous attackers (`MaxAttackers`) | Number of attack tokens per target | 2 | set in T76 |
| `R_search` | Radius around the last known location in which Search picks points (T20). Not in the proposal's parameter list | 600.0 cm | set in T76 |
| `AttackCooldown` | Minimum time between two attacks of one NPC (T27). Not in the proposal's parameter list | 1.2 s | set in T76 |
| `StaggerTime` | Time an NPC is staggered by a non-lethal hit, with no attacks (T27); since T31 a normal hit staggers only NPCs that are not attacking, since T33 a stagger hit staggers every NPC. Not in the proposal's parameter list | 0.4 s | set in T76 |
| `CircleRadiusMin` | Smallest circle radius around the target while waiting (T29). Not in the proposal's parameter list | 300.0 cm | set in T76 |
| `CircleRadiusMax` | Largest circle radius; kept below `EngageRadius` so waiting NPCs do not sit on the Chase line (T29; 450 cm until T29b). Not in the proposal's parameter list | 750.0 cm | set in T76 |
| `CircleStepDeg` | Angle of one circle move (T29). Not in the proposal's parameter list | 30.0 degrees | set in T76 |
| `CircleSpacing` | A circle point closer than this to another living NPC counts as blocked (T29). Not in the proposal's parameter list | 150.0 cm | set in T76 |
| `CircleSpeed` | Walk speed while circling (T29). Not in the proposal's parameter list | 200.0 cm/s | set in T76 |
| `CircleHoldTime` | Hold between side steps while waiting (T29a). Not in the proposal's parameter list | 1.8 s | set in T76 |
| `CircleShuffleDeg` | Angle of one side step (T29a). Not in the proposal's parameter list | 8.0 degrees | set in T76 |
| `CircleBandTol` | Distance from its own preferred radius at which a waiting NPC settles again (T29a). Not in the proposal's parameter list | 75.0 cm | set in T76 |
| `BurstPattern` | Burst lengths, separated by `\|`, picked by NPC id plus attacks made (T28a). Not in the proposal's parameter list | 2\|1\|3\|2 | set in T76 |
| `BurstGap` | Pause between swings of a burst (T28a). Not in the proposal's parameter list | 0.25 s | set in T76 |
| `BurstReach` | Extra reach beyond `AttackRange` within which a burst steps in and goes on (T28a). Not in the proposal's parameter list | 60.0 cm | set in T76 |
| `CircleRadiusPattern` | Preferred radius by NPC id, as a fraction of `CircleRadiusMin`..`CircleRadiusMax` (T29b). Not in the proposal's parameter list | 0.1\|0.55\|0.9\|0.3\|0.75 | set in T76 |
| `CircleRadiusJitter` | Largest fixed per-stay offset of the preferred radius (T29b). Not in the proposal's parameter list | 40.0 cm | set in T76 |
| `CircleSpacingExtra` | Extra spacing by NPC id, added to `CircleSpacing` (T29b). Not in the proposal's parameter list | 0\|60\|20\|100\|40 cm | set in T76 |
| `CircleBearingPattern` | Preferred side by NPC id, degrees from where the target faces (T29b). Not in the proposal's parameter list | 0\|35\|-50\|160\|-120 | set in T76 |
| `EngageTime` | Time an NPC stays engaged after a player hit (T28c). Not in the proposal's parameter list | 3.0 s | set in T76 |
| `EngageMax` | Longest engagement from the first hit (T28c). Not in the proposal's parameter list | 6.0 s | set in T76 |
| `EngageExtraBursts` | Extra bursts an engaged NPC may make without releasing (T28c). Not in the proposal's parameter list | 1 | set in T76 |
| `ReadyCount` | Number of queue places that move in early (attack queue). Not in the proposal's parameter list | 2 | set in T76 |
| `ReadyDelay` | Extra start delay per queue place for the early approach (attack queue). Not in the proposal's parameter list | 0.6 s | set in T76 |
| `ReadySpeedPattern` | Speed factor by NPC id for the early approach (attack queue). Not in the proposal's parameter list | 0.8\|1.0\|0.7\|0.9\|0.75 | set in T76 |
| `StuckMinProgress` | Distance the NPC must come closer to its destination within `T_stuck` to count as progress (T34). Not in the proposal's parameter list | 50.0 cm | set in T76 |
| `StuckMinMove` | Distance the NPC must move within `T_stuck` to count as progress (T34). Not in the proposal's parameter list | 150.0 cm | set in T76 |
| `StuckArriveTol` | Distance to the destination at which the NPC counts as arrived and is not watched (T34). Not in the proposal's parameter list | 150.0 cm | set in T76 |
| `StuckAltRadius` | Distance from the destination at which stage 2 looks for an alternative point (T34). Not in the proposal's parameter list | 400.0 cm | set in T76 |
| `T_unreach` | Time a target must stay unreachable by path before it counts as invalid (T35). Not in the proposal's parameter list | 3.0 s | set in T76 |

### Perception values

Set on the AIPerception component of `BP_AIC_Base`; recorded here, not in `DT_AIParams`. Blueprints in UE 5.8 offer only Get nodes for these sense-config values (no Set node), so the table cannot drive them at runtime (T17 step 1, outcome A, checked 23 Nov 2026). Values copied from the component on 23 Nov 2026.

| Setting | Value |
|---|---|
| Sight Radius | 2500 cm |
| Lose Sight Radius | 3000 cm |
| Peripheral Vision Half Angle Degrees | 60 |
| Sight Max Age | 5 s |
| Hearing Range | 1500 cm |
| Hearing Max Age | 5 s |

## 5. Event types

Priority follows the event classes in section 2.

Row names in DT_EventPriority equal the E_AIEvent display names; E_AIEvent starts with None, which has no row.

| Event type | Priority |
|---|---|
| `DIED` | 1 |
| `STAGGERED` | 1 |
| `HIT` | 1 |
| `ATTACKED` | 2 |
| `ENEMY_IN_MELEE` | 2 |
| `ENEMY_SEEN` | 3 |
| `TARGET_INVALID` | 3 |
| `ALARM` | 4 |
| `ALLY_DIED` | 4 |
| `GATE_OPENED` | 4 |
| `SQUAD_ORDER` | 4 |
| `NOISE` | 5 |
| `PATROL_TIMER` | 6 |
| `PERIODIC` | 6 |

## 6. Open points (for Bekhan to decide)

- ~~Token request without sight~~: closed 23 Dec 2026. Bekhan chose to ask for a token only while the target is seen (section 3, "Sight before attack"); T28 and T29 were tested again that day. Raised in T38: before the change, an NPC in Chase asked for an attack token by distance only (`EngageRadius`), without checking that it saw its target. A chasing defender within `EngageRadius` of a target it could not see therefore got a token and walked to the target's real position, instead of going to Search after `T_lose`. Seen on 23 Dec 2026 in the first layout of `L_StandInTest`, in Naive and Full.
- ~~State list~~: decided 22 Nov 2026. HoldPost and Regroup are separate states (see section 1).
- **Can a hit interrupt an attack?** (raised 8 Dec 2026, needed before T33.) The signed proposal lets priority 1 (death, stagger or hit reaction) pre-empt, and says swings cannot be interrupted "except by death or stagger". From 3 Dec 2026 the build let no hit interrupt an attack. Since T33 (8 Dec 2026) the build follows the proposal's wording: only death or a special stagger hit interrupts an attack, a normal hit does not. Built on Bekhan's go-ahead for T33 ("plan it and do it"); Bekhan to confirm that this is the final rule. T40 (14 Dec 2026): the oracle uses this rule provisionally (`scoring_oracle.md` C1, conditions 4.1 and 4.2); if confirmed, `DT_EventPriority` HIT `CanBreakCommitment` should become False in a later editor task so that the table matches the build.
- **"Never stuck longer than T_stuck" (SC2)** (raised 14 Dec 2026 in T40, needed before T41.) The proposal's SC2 says "never stuck longer than T_stuck", and SC1/SC2 have the target "0 stuck"; NF2 says "no permanent stuck state". The staged watchdog (T34) acts after `T_stuck` and its stages 2 and 3 each come another `T_stuck` later. Provisional reading in `scoring_oracle.md` (condition 2.2, G2): never longer than `T_stuck` without progress or a new recovery step; "0 stuck" = no permanent stuck state. Bekhan to confirm.
- ~~Search timing~~: closed 22 Dec 2026 (T37). The random 0 to 2 s on top of `T_search` stays and is drawn from the run seed through the NPC's stream (pick of 14 Dec 2026, as given in the T37 brief). The oracle accepts `T_search` to `T_search` + `SearchJitter` (`scoring_oracle.md` C3, condition 1.4).
- ~~Parameter names~~: Decided 23 Nov 2026: follow T05 (`K`, no `TokenRetry`); `TokenRetry` may be added in T28.
