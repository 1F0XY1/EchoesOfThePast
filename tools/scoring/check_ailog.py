"""Check one or more raw AI event logs (T21, state checks added in T19). Read-only.

Usage (from the repo root):
    python tools/scoring/check_ailog.py Saved/AILogs/<file>.csv [more files]

Reads columns by header name, never by position. Checks names against the
CSV tables the Data Tables are imported from (docs/design/Tables/), so a
renamed enum value shows up as an error. Never changes the log. Prints a
report; with --report FILE it also writes the report to a NEW file and
refuses to overwrite an existing one.

State checks (T19, FR2), per NPC:
- STATE_INIT has to_state and no from_state; at most one per NPC.
- every STATE_CHANGE pair From_To is a row of DT_AllowedTransitions;
- every STATE_CHANGE starts where the NPC's previous state row ended;
- an ILLEGAL_TRANSITION pair is NOT a row of DT_AllowedTransitions
  (otherwise the guard refused a legal change).

Timing checks (T20, FR2, scenario 1), per NPC. T_lose and T_search are read
from that NPC's PARAMS row (key=value pairs in detail), never typed here:
- each Chase > Search STATE_CHANGE comes at least T_lose after the NPC's last
  PERCEPTION SIGHT_LOST, with no SIGHT_GAINED between them. Exception (T27
  step 15c): an NPC that entered Chase with reason attacked;... and has not
  seen anyone since starts its T_lose timer on entering Chase, so for it the
  time is measured from that STATE_CHANGE (or the later SIGHT_LOST). A Chase >
  Search with reason stuck_fallback (T34 stuck watchdog) or target_invalid (T35
  target watchdog) is not a lost target and is not checked here (see the stuck
  and target checks);
- each Search > Patrol or Search > HoldPost STATE_CHANGE with reason
  search_timeout comes at least T_search after the NPC entered Search, and
  (T30 look-around) at most T_search + SEARCH_JITTER (2 s) after it.
SIGHT_GAINED / SIGHT_LOST are counted per NPC for any target (T16 keeps one
HasSight flag per NPC; per-target sight comes with T35).
--tol (seconds) allows a row to come slightly early; the default only covers
the rounding of time_s in the file.

Damage and death checks (T24), per npc_id (rows written by BPC_Health; the
npc_id is the damaged actor, e.g. "Player", target_id the damage causer):
- DAMAGE detail has numeric amount, health and max; health equals the
  previous DAMAGE row's health (max for the first) minus amount, clamped at 0
  (0.01 tolerance for rounding in the file);
- DEATH comes at most once, after a DAMAGE row with health 0 (a different
  time_s from that DAMAGE row is a warning);
- no DAMAGE row after DEATH; a PERCEPTION row after DEATH is a warning;
- an NPC with a STATE_INIT: its next state row after DEATH is STATE_CHANGE
  > Dead at the same time_s, no state row follows that, and an NPC that died
  without ever reaching Dead is an error at the end of the file.

Attack, hit and death checks (T27), per NPC. AttackCooldown and StaggerTime
are read from that NPC's PARAMS row, never typed here:
- a STATE_CHANGE > Attack never has event HIT or STAGGERED, and comes at
  least StaggerTime after the NPC's last EVENT_ACCEPTED HIT or STAGGERED;
- each WaitCircle > Attack comes at least AttackCooldown after the NPC's last
  Attack > WaitCircle;
- dead NPCs never attack: no DAMAGE row whose target_id (the causer) is an
  NPC that already has a DEATH row;
- no EVENT_POSTED HIT, STAGGERED or ATTACKED for an NPC after its health 0
  DAMAGE row (lethal hits post only DIED) or after its DEATH;
- DIED through the arbiter: for an NPC with a STATE_INIT, DEATH is followed
  at the same time_s by EVENT_POSTED DIED, and its STATE_CHANGE > Dead has
  event DIED. This is an ERROR in a file that has at least one EVENT_POSTED
  DIED row (the T27 death path is built) and only a WARNING in other files,
  so logs from the T24 direct death path still pass.
The T27 plan's "DAMAGE for Player after the player's DEATH" warning is
already covered, more strictly, by the T24 error "DAMAGE after DEATH".
T28: a WaitCircle > Attack of an NPC that entered WaitCircle from Chase
(no_token) and never attacked before has no Attack > WaitCircle to measure
the cooldown from; that case is skipped, not an error.

Attack-token checks (T28, FR6, NF2, scenarios 4 and 5). max and lease are
read from the TOKEN rows' own detail, never typed here:
- TOKEN_GRANTED/DENIED/RELEASED/EXPIRED have a target_id; detail has numeric
  holders and max, and leases=on|off. npc_id may be empty only on
  TOKEN_EXPIRED reason=holder_dead (holder actor already destroyed);
- holder count per target, rebuilt from GRANTED (+1) and RELEASED/EXPIRED
  (-1): never above max, always equal to the row's holders; no GRANTED to an
  NPC that already holds on that target, no RELEASED/EXPIRED for an NPC that
  does not hold;
- no attack without a token: at every STATE_CHANGE > Attack the NPC holds a
  token (its TOKEN_GRANTED comes just before, or it already held one);
- an NPC still in Attack after its token was taken away (lease expiry,
  target_dead) is a WARNING (stuck swing, T33/T34);
- every Attack > WaitCircle comes right after (same time_s) a TOKEN_RELEASED
  for that NPC with reason attack_done or attack_interrupted, unless its
  token was already taken away during the swing;
- with leases=on, an NPC's DEATH while holding a token is followed at the
  same time_s by TOKEN_RELEASED reason=dead; no TOKEN row for an NPC after its
  DEATH (except that release); no TOKEN_GRANTED for a target after the
  target's DEATH;
- stale tokens (scenario 4 "0 stale tokens"): with leases=on, a TOKEN_DENIED
  on a target while one of its leases is older than lease (+ --tol) is an
  error;
- all of the above only in files with at least one TOKEN row, so logs from
  before T28 (no token system) still pass;
- fairness (report only, FairnessLimit not set until T40): the largest
  waited= per file, and NPCs that were denied but never granted afterwards,
  are printed as INFO lines; nothing is judged.
T28a (attack bursts): every swing writes TOKEN_RENEWED (reason=hit;hit=n;age=)
for the NPC's own lease. The stale-token rule measures a lease from its last
GRANTED or RENEWED row; TOKEN_RENEWED for an NPC that holds no token is an
error. The longest hold (GRANTED to RELEASED/EXPIRED, with its renewals) is
printed as INFO; nothing is judged.
Combat-feel checks (T28a burst sizes, T28c engaged NPC, T31 committed attacks,
attack queue; combat_feel_checks below, rule list in ai_log_format.md 3.7).
T29: TOKEN_RELEASED reason=approach_failed (Attack gave the token back because
the walk in failed) counts like attack_done: Attack > WaitCircle approach_failed
follows it at the same time_s.

Wait/circle checks (T29, FR6, scenario 5). EngageRadius and AttackCooldown
are read from the NPC's PARAMS row, never typed here. Only files with at least
one STATE_CHANGE > WaitCircle that has dist= in its detail are checked:
- every Chase > Attack and Chase > WaitCircle with dist= has dist at or below
  EngageRadius (+1 cm for rounding);
- every WaitCircle > Chase target_left_range has dist above EngageRadius,
  except after the death of the NPC's target (target= of its last state row),
  which is counted as INFO (re-targeting comes in T35);
- every Chase > WaitCircle no_token has a TOKEN_DENIED for that NPC at the
  same time_s, or the NPC is still waiting (its last TOKEN_DENIED is later
  than its last TOKEN_GRANTED; only the first refusal is logged, T28);
- every Chase > WaitCircle cooldown comes less than AttackCooldown after the
  NPC's last Attack > WaitCircle;
- every Attack > WaitCircle approach_failed comes right after (same time_s)
  TOKEN_RELEASED approach_failed for that NPC, unless its token was already
  taken away during the attack (target_dead or lease);
- circling (report only): WaitCircle stays longer than AttackCooldown that
  left with moves=0 are printed as INFO; nothing is judged;
- fall-back condition (report only): NOTE fallback_due rows counted per why=.

Commitment-window checks (T31, FR3, scenario 4). The window is the Attack state.
CanBreakCommitment is read from DT_EventPriority.csv and T_stale from the NPC's
PARAMS row. Only files with at least one EVENT_QUEUED rule=commitment are checked:
- no EVENT_ACCEPTED for an NPC in Attack unless the event may break the window;
- rule=commitment only for an NPC in Attack, and only on an event that may not
  break the window;
- every held event later has an EVENT_ACCEPTED or EVENT_EXPIRED row with the same
  id, or the arbiter was reset, or the log ended before the event could expire
  (T_stale + STALE_DELAY after it was held);
- held events by outcome and window lengths are printed as INFO; nothing is judged.

Minimum dwell time checks (T32, FR3, scenarios 1 and 3). T_dwell is read from the
NPC's PARAMS row and event priorities from the rows. The priority of a state is the
priority of the event in the STATE_CHANGE that entered it (ROUTINE = 6 if none).
Judged only in files with at least one EVENT_QUEUED rule=dwell, or with --dwell:
- no STATE_CHANGE less than T_dwell (+ --tol) after the NPC's previous STATE_CHANGE,
  unless its event has a higher priority than the state it leaves, it ends Attack
  (commitment window, T31) or it goes to Dead. The spawn state has no dwell time.
  T35 (13 Dec 2026): also not for a change with event TARGET_INVALID at the same
  time_s as the NPC's Attack > ... change (the event was held by the commitment
  window and is accepted as the attack ends, the exception below; the target is no
  longer valid, so the NPC does not wait in a state that has no target);
- no EVENT_ACCEPTED of an event of equal or lower priority during the dwell time,
  except priority 1 events (CanBreakCommitment) and the queue evaluated at the
  moment an attack ends (same time_s as Attack > ...);
- rule=dwell only during a dwell time, and only on an event that has to wait;
- every event held with rule=dwell is later accepted, expired or reset, or the log
  ended before it could expire (as for rule=commitment).
Report only, in every file (INFO): state reversals (A > B > A) with B shorter than
T_dwell, the "oscillations" metric of the proposal; scoring belongs to T40 and T41.

Recovery checks (T33, FR3, scenario 4). StaggerTime is read from the NPC's PARAMS row.
Only files with at least one RECOVERY_START are checked, so older logs still pass:
- every accepted STAGGERED, and every accepted HIT outside Attack, is followed at the
  same time_s by RECOVERY_START with that event; a HIT in Attack never is (committed);
- action= is the state the NPC was in. If that was Attack (and the NPC lives), Attack >
  WaitCircle attack_interrupted comes between the event and RECOVERY_START, and with
  token=yes also TOKEN_RELEASED attack_interrupted. attack_interrupted never comes
  without a RECOVERY_START;
- STATE_CHANGE > Dead follows a RECOVERY_START with event DIED at the same time_s;
- every RECOVERY_START gets a RECOVERY_END unless the NPC dies or the log ends first
  (StaggerTime + STALE_DELAY). took= is the time since the first RECOVERY_START of that
  recovery (again=no), and the END is at least StaggerTime after the last one;
- during a recovery the NPC holds no token and deals no damage.
Report only (INFO): recoveries by action, and recovery times; no limit is set (T40).

Stuck-watchdog checks (T34, navigation robustness). T_stuck is read from the NPC's
PARAMS row. Only files with at least one STUCK or STUCK_END row are checked, so
older logs still pass:
- STUCK only in Patrol, HoldPost, Investigate, Alert, Chase or Search, never after
  the NPC is Dead, and its state= is the NPC's state;
- within one incident the stages go 1 > 2 > 3 (stage 3 with after=alt_none comes
  right after stage 1); rows with action=none (recovery off) are all stage 1;
- two STUCK rows of an NPC are at least T_stuck apart (STUCK_TOL early), except a
  row with after= (stage 3 when no detour point was found or the detour failed);
- a stage 3 row is followed at the same time_s by STUCK_END reason=fallback; with
  action search or home, or post_here from Alert, also by STATE_CHANGE with reason
  stuck_fallback, and every such STATE_CHANGE has its stage 3 row;
- every STUCK_END closes an open incident, its took= is the time since the incident's
  first STUCK row, and reason=state_change follows a STATE_CHANGE to its to= state at
  the same time_s. An incident still open at the end of the log is a WARNING.
- T34b (12 Dec 2026), blocked walk-in: a STUCK row with src=approach_failed is allowed
  in WaitCircle only, and only after at least 2 STATE_CHANGE Attack > WaitCircle
  reason=approach_failed in a row for that NPC (a finished attack or a state other
  than Attack or WaitCircle starts the count again). Its incident opens at stage 2
  (detour), or at stage 1 action=none with recovery off, or at stage 3 with
  after=alt_none; stage 3 action=chase is followed by STATE_CHANGE WaitCircle > Chase
  reason=stuck_fallback. These rows are not held to the T_stuck spacing.
Report only (INFO): incidents by end reason, STUCK rows by stage and action, and
incident times.

Version checks (T36, FR6). The flags of a run are read from RUN_START and compared
by name with its row of DT_AIVersions.csv (--tables). A log without flags (before
T36) gets one WARNING and is judged with every layer on, as before. Errors:
- more than one version in the file, a version not Baseline/Naive/Full, or a file
  name whose version differs from the column;
- RUN_START flags missing, not on/off, or different from the DT_AIVersions row;
- a PARAMS row without the run's version= or with other flags;
- tokens_ready leases/engprio or TOKEN_* leases not the run's flag (leases not
  compared after a NOTE test_Z, key Z toggles leases at runtime);
- NOTE version_error; NOTE baseline_stub with scripted=off; NOTE recovery_off
  with recov=on; EVENT_PREEMPTED rule=latest with arb=on; RECOVERY_START or
  RECOVERY_END with recov=off.
WARNING: NOTE baseline_stub (Baseline stub, not for evaluation until T53).
Layer gating: rules of a layer whose flag is off still run, but what they find is
an INFO line "<version>: (layer off: ...) ..." instead of an error or warning:
commitment and the committed-attack rules (commit), dwell (dwell), recovery
(recov) and the alarm engaged rule (arb). Format rules stay errors; the token and
stuck rules follow leases= and action=none in the rows and stay errors. T35: the
target-watchdog behaviour rules (tgtwd) are reported as "<version>: (layer off:
target) ..." lines, with kept_s (how long NPCs kept an invalid target).

Target-watchdog checks (T35, FR3/FR6, scenarios 2 and 4; ai_log_format.md 3.14).
Only files with INVALID_TARGET/RETARGET/NOTE ignored_invalid rows or T_unreach in
PARAMS (the T35 build) are checked:
- INVALID_TARGET only in Chase, WaitCircle or Attack; NOTE ignored_invalid only
  with tgtwd=on;
- INVALID_TARGET why is dead, gone, not_enemy or unreachable (unreachable has a
  numeric for=), action is posted or none, and action=none exactly when tgtwd=off;
  state= is the NPC's state; why=dead needs an earlier DEATH of target_id;
- action=posted has an EVENT_POSTED TARGET_INVALID of that NPC at the same time_s;
- an NPC in Chase, WaitCircle or Attack whose target (target= of its last state
  row, or its last RETARGET) dies writes INVALID_TARGET why=dead within 0.55 s
  (0.25 s tick plus margin), unless it has left the fight by then;
- tgtwd=on: every incident ends with exactly one RETARGET (one still open at the
  end of the log is a WARNING); its why=/from= match the INVALID_TARGET, took= is
  the incident time (0.05 s tolerance); action=retarget names a new target that has
  not died, and from WaitCircle comes with STATE_CHANGE WaitCircle > Chase
  reason=retarget at the same time_s; action=search comes with STATE_CHANGE >
  Search (or > Chase) reason=target_invalid at the same time_s, and the reverse;
- tgtwd=on: no EVENT_POSTED ENEMY_SEEN with a source that has died, and no
  STATE_CHANGE into Chase/WaitCircle/Attack with target=<dead> later than 0.55 s
  after that DEATH;
- tgtwd=off: no RETARGET row at all.
Report only (INFO): incidents by why, endings by action, the longest took=,
ignored sightings by why. Codes written by T35: STATE_CHANGE reason=retarget and
reason=target_invalid, EVENT_CLEARED reason=retargeted, no_target, target_valid and
target_invalid, NOTE ignored_invalid, TOKEN_RELEASED reason=target_invalid and
target_gone, burst end=target_gone.

Run-controller checks (T37, ai_log_format.md 3.15; oracle V1, V3, V5, V7), every file:
- one scenario (SC1 to SC5, STRESS, DEV, TEST, TEST2) and one seed per file, matching the
  file name; DEV runs have seed 0, harness runs (scenario not DEV) do not;
- harness RUN_END reason is complete, timeout or aborted (aborted: INFO, excluded
  by V7); a NOTE run_error is followed by RUN_END reason=aborted;
- a harness run has exactly one SCENARIO setup row (unless it was aborted by a
  run_error first), before any other SCENARIO row and before the PARAMS rows of
  the NPCs it places; it has the keys map, seedset, seedidx, batch, run, timeout,
  subjects, n; n equals the number of spawn.<id>=x|y|z|yaw keys; every subject has
  a spawn key;
- every SCENARIO mark of a planned kind has planned= equal to t.<kind> of the
  setup row and does not come before it; a planned kind without a mark is a
  WARNING (V5) unless the run ended before its planned time (INFO);
- PARAMS stream= (T37 sitting 4): all PARAMS rows or none have it; it equals
  seed x 1000 + 100/200/300 (D/A/C) + the id digits. None in a harness run: WARNING.

Player stand-in checks (T38, ai_log_format.md 3.16; oracle V6). Only files with at
least one PLAYER_ACTION row are checked:
- npc_id is Player; detail has act (Move, Stop, Attack, Die), kind, phase (start,
  swing, end) and numeric x and y; an end has a valid result and a numeric took=;
  result= appears only on an end;
- swing only inside an open Attack, with target_id and n counting up from 1;
- every start has exactly one end with the same act and kind; actions never
  overlap. A start still open at RUN_END is INFO; one open in a log without
  RUN_END is INFO too (the run crashed, V1);
- the SCENARIO setup row has standin=yes with route, p.start, p.show, p.hide
  (x|y) and invuln (yes or no);
- an end with result=failed, interrupted or dead on kind show or hide is a WARNING
  that names V6 (the stand-in did not do what the seed asked; the run is judged
  in the validity check, not here).

Sight checks (sight before attack, 23 Dec 2026, ai_log_format.md 3.17). Only NPCs
whose PARAMS row has sight_rule=1 (the last key; builds before that have none):
- an NPC that does not see its target (its last PERCEPTION for that target is
  SIGHT_LOST, or it has none) gets no token (TOKEN_GRANTED), is not refused one
  (TOKEN_DENIED: it may not even ask) and does not go Chase > Attack, Chase >
  WaitCircle or WaitCircle > Attack. Rows count in file order, so a sighting and
  a grant at the same time_s are judged correctly. After NOTE ignored_invalid for
  the target the sight is unknown and nothing is reported;
- WaitCircle > Chase reason=sight_blocked: the NPC does not see its target, and it
  is at least T_dwell in WaitCircle and T_dwell since SIGHT_LOST (0.1 s tolerance:
  the NPC looks every 0.1 s).
INFO: the number of sight_blocked rows, the returns to the fight within 1.5 s after
one, and the longest time in Chase without sight of the target.
"""
import argparse
import csv
import os
import statistics
import sys

REQUIRED = ["time_s", "seq", "run_id", "scenario", "version", "seed", "record",
            "npc_id", "role", "event", "priority", "from_state", "to_state",
            "target_id", "detail", "ai_ms", "fps"]
# Values of E_LogRecord (T21). Add new ones here when a later task adds them.
RECORDS = {"RUN_START", "RUN_END", "PARAMS", "PERCEPTION", "NOTE",
           "EVENT_POSTED", "EVENT_ACCEPTED", "EVENT_QUEUED", "EVENT_EXPIRED",
           "EVENT_PREEMPTED", "STATE_CHANGE", "ILLEGAL_TRANSITION", "EVENT_CLEARED",
           "STATE_INIT", "DAMAGE", "DEATH",
           "TOKEN_GRANTED", "TOKEN_DENIED", "TOKEN_RELEASED", "TOKEN_EXPIRED",
           "TOKEN_RENEWED", "ENGAGED", "ENGAGE_END", "QUEUE_POS",
           "ALARM_RAISED", "SHOUT", "RECOVERY_START", "RECOVERY_END",
           "STUCK", "STUCK_END", "INVALID_TARGET", "RETARGET", "SCENARIO",
           "PLAYER_ACTION"}
TOKEN_RECORDS = {"TOKEN_GRANTED", "TOKEN_DENIED", "TOKEN_RELEASED", "TOKEN_EXPIRED",
                 "TOKEN_RENEWED"}
ROLES = {"Defender", "Ally", "Commander", "TestDummy"}
# T36: E_AIVersion values, and the flag keys of RUN_START/PARAMS mapped to the
# columns of DT_AIVersions.csv (S_VersionFlags), by name.
VERSIONS = ("Baseline", "Naive", "Full")
FLAG_KEYS = {"arb": "UseArbiter", "commit": "UseCommitment", "dwell": "UseDwell",
             "recov": "UseRecovery", "stuck": "UseStuckRecovery", "leases": "UseLeases",
             "engprio": "UseEngagePriority", "tgtwd": "UseTargetWatchdog",
             "scripted": "UseScriptedTree"}
# T36 codes: EVENT_PREEMPTED rule=latest (arbiter off), NOTE recovery_off (recovery
# off), NOTE baseline_stub (scripted tree not built yet), NOTE version_error (no
# DT_AIVersions row for the chosen version).
T36_NOTES = ("recovery_off", "baseline_stub", "version_error")
# T37: scenario names (T21 plus TEST, the harness test map, and TEST2, the T38
# stand-in test map), harness RUN_END reasons
# (oracle E2, V7), seed sets, and the keys every SCENARIO setup row has.
SCENARIOS = {"SC1", "SC2", "SC3", "SC4", "SC5", "STRESS", "DEV", "TEST", "TEST2"}
RUN_END_REASONS = ("complete", "timeout", "aborted")
SEED_SETS = ("Eval", "Pilot", "Manual", "DEV")
SETUP_KEYS = ("map", "seedset", "seedidx", "batch", "run", "timeout", "subjects", "n")
STREAM_ROLE = {"D": 100, "A": 200, "C": 300}  # T37 sitting 4: GetNPCStreamSeed


def table_names(path, columns):
    names = set()
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            for c in columns:
                names.add(row[c].strip())
    return names


def table_pairs(path):
    with open(path, newline="", encoding="utf-8") as f:
        return {(row["From"].strip(), row["To"].strip()) for row in csv.DictReader(f)}


def breaking_events(path):
    """Events whose CanBreakCommitment is True in DT_EventPriority.csv (T31)."""
    with open(path, newline="", encoding="utf-8") as f:
        return {row["---"].strip() for row in csv.DictReader(f)
                if row["CanBreakCommitment"].strip().lower() == "true"}


def version_table(path):
    """T36: DT_AIVersions.csv -> {version: {flag key: True/False}}, or None if the
    file is missing. Columns are read by name (FLAG_KEYS)."""
    if not os.path.exists(path):
        return None
    out = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            out[row["---"].strip()] = {k: row[c].strip().lower() == "true" for k, c in FLAG_KEYS.items()}
    return out


def flag_text(flags):
    return ";".join(f"{k}={'on' if flags[k] else 'off'}" for k in FLAG_KEYS)


def version_checks(path, rows, vtable, errors, warnings, counts):
    """T36 version checks. Returns (version, flags): flags is {key: True/False} from
    RUN_START, or None for a log from before T36 (no flags), which is then judged as
    before (every layer rule on) with one WARNING."""
    versions = {r["version"] for r in rows}
    v = rows[0]["version"]
    first = parse_detail(rows[0]["detail"] or "") if rows[0]["record"] == "RUN_START" else {}
    present = [k for k in FLAG_KEYS if k in first]
    if not present:
        warnings.append("RUN_START has no version flags (log from before T36); all layer rules "
                        "are checked as for Full")
        return v, None
    # a T36 log: every mismatch below is an error
    if len(versions) != 1:
        errors.append(f"more than one version in the file: {sorted(versions)}")
    if v not in VERSIONS:
        errors.append(f"line 2: version {v!r} is not one of {', '.join(VERSIONS)}")
    parts = os.path.basename(path).split("_")
    if len(parts) > 1 and parts[1] != v:
        errors.append(f"file name says version {parts[1]!r}, the version column says {v!r}")
    flags = {}
    for k in FLAG_KEYS:
        if first.get(k) not in ("on", "off"):
            errors.append(f"line 2: RUN_START needs {k}=on|off, got {first.get(k)!r}")
        flags[k] = first.get(k) == "on"
    if vtable is None:
        warnings.append("DT_AIVersions.csv not found in --tables; RUN_START flags not compared")
    elif v not in vtable:
        errors.append(f"line 2: no DT_AIVersions row for version {v!r}")
    else:
        diff = [k for k in FLAG_KEYS if vtable[v][k] != flags[k]]
        if diff:
            errors.append(f"line 2: RUN_START flags differ from DT_AIVersions row {v}: "
                          + ", ".join(f"{k}={'on' if flags[k] else 'off'} (table "
                                      f"{'on' if vtable[v][k] else 'off'})" for k in diff))
    leases_fixed = True  # until a NOTE test_Z (key Z toggles leases at runtime)
    stubs = 0
    for i, r in enumerate(rows, start=2):
        where = f"line {i}"
        rec, d = r["record"], parse_detail(r["detail"] or "")
        if rec == "PARAMS" and r["npc_id"]:
            if d.get("version") != v:
                errors.append(f"{where}: PARAMS for {r['npc_id']} has version={d.get('version')!r}, "
                              f"the run is {v!r}")
            bad = [k for k in FLAG_KEYS if d.get(k) != ("on" if flags[k] else "off")]
            if bad:
                errors.append(f"{where}: PARAMS for {r['npc_id']} flags differ from RUN_START: "
                              + ", ".join(f"{k}={d.get(k)!r}" for k in bad))
        elif rec == "NOTE" and "test_Z" in d:
            leases_fixed = False
        elif rec == "NOTE" and "tokens_ready" in d:
            for k in ("leases", "engprio"):
                want = "on" if flags[k] else "off"
                if d.get(k) != want and (k != "leases" or leases_fixed):
                    errors.append(f"{where}: tokens_ready {k}={d.get(k)!r}, the run has {k}={want}")
        elif rec in TOKEN_RECORDS and leases_fixed and "leases" in d:
            want = "on" if flags["leases"] else "off"
            if d["leases"] != want:
                errors.append(f"{where}: {rec} leases={d['leases']}, the run has leases={want}")
        elif rec == "NOTE" and "version_error" in d:
            errors.append(f"{where}: NOTE version_error (no DT_AIVersions row): {r['detail']}")
        elif rec == "NOTE" and "baseline_stub" in d:
            stubs += 1
            if not flags["scripted"]:
                errors.append(f"{where}: NOTE baseline_stub, but the run has scripted=off")
        elif rec in ("RECOVERY_START", "RECOVERY_END") and not flags["recov"]:
            errors.append(f"{where}: {rec} for {r['npc_id']}, but the run has recov=off")
        elif rec == "NOTE" and "recovery_off" in d and flags["recov"]:
            errors.append(f"{where}: NOTE recovery_off, but the run has recov=on")
        elif rec == "EVENT_PREEMPTED" and d.get("rule") == "latest" and flags["arb"]:
            errors.append(f"{where}: EVENT_PREEMPTED rule=latest, but the run has arb=on")
    if stubs:
        warnings.append(f"Baseline stub, not for evaluation (T53): {stubs} NOTE baseline_stub "
                        f"(the scripted tree is not built; NPCs ran the decision tree)")
    counts["notes"].append(f"version: {v}, {flag_text(flags)}")
    return v, flags


def stream_seed(seed, npc):
    """T37: the per-NPC stream seed of GetNPCStreamSeed: run seed x 1000 + role
    number (D 100, A 200, C 300, other 900) + the digits of the id."""
    try:
        digits = int(npc[1:])
    except ValueError:
        return None
    return seed * 1000 + STREAM_ROLE.get(npc[:1], 900) + digits


def harness_checks(path, rows, errors, warnings, counts):
    """T37 run-controller checks (ai_log_format.md 3.15; oracle V1, V3, V5, V7).
    Scenario and seed columns, harness RUN_END reasons, NOTE run_error, the SCENARIO
    setup row and its marks, PARAMS stream=. A DEV file without SCENARIO rows is
    judged as before."""
    scen = {r["scenario"] for r in rows}
    seeds = {r["seed"] for r in rows}
    sc, sd = rows[0]["scenario"], rows[0]["seed"]
    if len(scen) != 1:
        errors.append(f"more than one scenario in the file: {sorted(scen)}")
    if sc not in SCENARIOS:
        errors.append(f"line 2: scenario {sc!r} is not one of {', '.join(sorted(SCENARIOS))}")
    if len(seeds) != 1:
        errors.append(f"more than one seed in the file: {sorted(seeds)}")
    try:
        seed = int(sd)
    except ValueError:
        errors.append(f"line 2: seed {sd!r} is not a whole number")
        seed = None
    parts = os.path.basename(path).split("_")
    if parts and parts[0] != sc:
        errors.append(f"file name says scenario {parts[0]!r}, the scenario column says {sc!r}")
    if len(parts) > 2 and parts[2] != f"seed{sd}":
        errors.append(f"file name says {parts[2]!r}, the seed column says {sd!r}")
    harness = sc != "DEV"
    if sc == "DEV" and seed not in (None, 0):
        errors.append(f"line 2: DEV run with seed {seed} (DEV runs have seed 0)")
    if harness and seed == 0:
        errors.append("line 2: harness run with seed 0 (seed 0 is for DEV runs)")

    # RUN_END reason (E2, V7) and NOTE run_error
    end = rows[-1] if rows[-1]["record"] == "RUN_END" else None
    end_d = parse_detail(end["detail"] or "") if end else {}
    reason = end_d.get("reason")
    if harness and end is not None:
        if reason not in RUN_END_REASONS:
            errors.append(f"line {len(rows) + 1}: harness RUN_END reason={reason!r}, expected "
                          f"one of {', '.join(RUN_END_REASONS)}")
        elif reason == "aborted":
            counts["notes"].append(f"run: aborted (why={end_d.get('why', '')!r}); excluded by V7")
        else:
            counts["notes"].append(f"run: {reason}")
    run_errors = [(i, r) for i, r in enumerate(rows, start=2)
                  if r["record"] == "NOTE" and "run_error" in parse_detail(r["detail"] or "")]
    for i, r in run_errors:
        if reason != "aborted":
            errors.append(f"line {i}: NOTE run_error ({r['detail']}) but the run does not end "
                          f"RUN_END reason=aborted")
        counts["notes"].append(f"run: run_error at line {i}: {r['detail']}")

    # SCENARIO setup row (E1) and marks (V5)
    scen_rows = [(i, r) for i, r in enumerate(rows, start=2) if r["record"] == "SCENARIO"]
    setups = [(i, r) for i, r in scen_rows if (r["detail"] or "").split(";")[0] == "setup"]
    if harness and not setups and not run_errors and end is not None:
        errors.append("harness run without a SCENARIO setup row")
    if len(setups) > 1:
        errors.append(f"{len(setups)} SCENARIO setup rows (lines "
                      f"{', '.join(str(i) for i, _ in setups)}); expected one")
    if scen_rows and setups and scen_rows[0][0] != setups[0][0]:
        errors.append(f"line {scen_rows[0][0]}: SCENARIO {scen_rows[0][1]['detail']!r} before the "
                      f"setup row (line {setups[0][0]})")
    if scen_rows and not setups:
        errors.append(f"line {scen_rows[0][0]}: SCENARIO marks without a setup row")
    planned = {}
    setup_t, setup_line = None, None
    if setups:
        setup_line, sr = setups[0]
        setup_t = float(sr["time_s"])
        d = parse_detail(sr["detail"] or "")
        missing = [k for k in SETUP_KEYS if k not in d]
        if missing:
            errors.append(f"line {setup_line}: SCENARIO setup is missing keys {missing}")
        if d.get("seedset") not in SEED_SETS:
            errors.append(f"line {setup_line}: seedset={d.get('seedset')!r}, expected one of "
                          f"{', '.join(SEED_SETS)}")
        elif (d["seedset"] == "DEV") != (sc == "DEV"):
            errors.append(f"line {setup_line}: seedset={d['seedset']} in a {sc} run")
        spawn = {k[len("spawn."):]: v for k, v in d.items() if k.startswith("spawn.")}
        for npc, v in spawn.items():
            vals = v.split("|")
            if len(vals) != 4 or not all(x.lstrip("-").replace(".", "", 1).isdigit() for x in vals):
                errors.append(f"line {setup_line}: spawn.{npc}={v!r}, expected x|y|z|yaw numbers")
        try:
            n = int(d.get("n", ""))
            if n != len(spawn):
                errors.append(f"line {setup_line}: n={n} but {len(spawn)} spawn. keys")
        except ValueError:
            errors.append(f"line {setup_line}: n={d.get('n')!r} is not a whole number")
        subjects = [x for x in d.get("subjects", "").split("|") if x]
        for npc in subjects:
            if npc not in spawn:
                errors.append(f"line {setup_line}: subject {npc} has no spawn.{npc} key")
        for i, r in enumerate(rows, start=2):
            if r["record"] == "PARAMS" and r["npc_id"] in spawn and i < setup_line:
                errors.append(f"line {i}: PARAMS for {r['npc_id']} before the SCENARIO setup row "
                              f"(Auto Possess AI not Disabled?)")
        try:
            float(d.get("timeout", ""))
        except ValueError:
            errors.append(f"line {setup_line}: timeout={d.get('timeout')!r} is not a number")
        for k, v in d.items():
            if k.startswith("t."):
                try:
                    planned[k[2:]] = float(v)
                except ValueError:
                    errors.append(f"line {setup_line}: {k}={v!r} is not a number")
        counts["notes"].append(f"setup: subjects={'|'.join(subjects)}, n={d.get('n')}, "
                               f"seedset={d.get('seedset')}, run={d.get('run')}, "
                               f"{len(planned)} planned events")
    marked = {}
    for i, r in scen_rows:
        kind = (r["detail"] or "").split(";")[0]
        if kind == "setup" or setup_t is None:
            continue
        marked.setdefault(kind, []).append(i)
        md = parse_detail(r["detail"] or "")
        if kind in planned:
            try:
                pv = float(md.get("planned", ""))
                if abs(pv - planned[kind]) > 0.006:
                    errors.append(f"line {i}: SCENARIO {kind} planned={pv:g}, the setup row says "
                                  f"t.{kind}={planned[kind]:g}")
            except ValueError:
                errors.append(f"line {i}: SCENARIO {kind} has no numeric planned=")
            if float(r["time_s"]) - setup_t < planned[kind] - 0.05:
                warnings.append(f"line {i}: SCENARIO {kind} at {float(r['time_s']) - setup_t:.2f} s "
                                f"after setup, before its planned time {planned[kind]:g} s")
    end_rel = float(end["time_s"]) - setup_t if (end is not None and setup_t is not None) else None
    for kind, tk in sorted(planned.items(), key=lambda x: x[1]):
        if kind in marked:
            continue
        if end_rel is not None and end_rel < tk + 0.05:
            counts["notes"].append(f"setup: {kind} (planned {tk:g} s) not reached, the run ended "
                                   f"at {end_rel:.2f} s")
        else:
            warnings.append(f"V5: planned event {kind} (t.{kind}={tk:g}) has no SCENARIO mark")

    # PARAMS stream= (T37 sitting 4, oracle E6)
    prm = [(i, r) for i, r in enumerate(rows, start=2) if r["record"] == "PARAMS" and r["npc_id"]]
    with_stream = [(i, r) for i, r in prm if "stream" in parse_detail(r["detail"] or "")]
    if prm and not with_stream:
        if harness:
            warnings.append("PARAMS rows have no stream= (AI randomness not seeded; build before "
                            "T37 sitting 4)")
    else:
        for i, r in prm:
            v = parse_detail(r["detail"] or "").get("stream")
            want = stream_seed(seed, r["npc_id"]) if seed is not None else None
            if v is None:
                errors.append(f"line {i}: PARAMS for {r['npc_id']} has no stream= (other NPCs have it)")
            elif want is not None and v != str(want):
                errors.append(f"line {i}: PARAMS for {r['npc_id']} stream={v}, expected {want} "
                              f"(seed x 1000 + role number + id digits)")


# T38: values of PLAYER_ACTION detail (E_StandInAction names, phases, results).
ACTS = ("Move", "Stop", "Attack", "Die")
ACT_PHASES = ("start", "swing", "end")
ACT_RESULTS = {"Move": ("reached", "failed", "interrupted", "dead"),
               "Stop": ("done", "interrupted", "dead"),
               "Attack": ("done", "target_dead", "no_target", "failed", "interrupted", "dead"),
               "Die": ("done", "dead")}
STANDIN_KEYS = ("route", "p.start", "p.show", "p.hide", "invuln")
V6_RESULTS = ("failed", "interrupted", "dead")


def standin_checks(rows, errors, warnings, counts):
    """T38 player stand-in checks (ai_log_format.md 3.16; oracle V6). Only files with
    PLAYER_ACTION rows are checked."""
    acts = [(i, r) for i, r in enumerate(rows, start=2) if r["record"] == "PLAYER_ACTION"]
    if not acts:
        return
    setup = next((parse_detail(r["detail"] or "") for r in rows if r["record"] == "SCENARIO"
                  and (r["detail"] or "").split(";")[0] == "setup"), None)
    if setup is None or setup.get("standin") != "yes":
        errors.append("PLAYER_ACTION rows but no SCENARIO setup row with standin=yes")
    else:
        missing = [k for k in STANDIN_KEYS if k not in setup]
        if missing:
            errors.append(f"SCENARIO setup has standin=yes but is missing keys {missing}")
        for k in ("p.start", "p.show", "p.hide"):
            if k in setup:
                try:
                    if len([float(x) for x in setup[k].split("|")]) != 2:
                        raise ValueError
                except ValueError:
                    errors.append(f"SCENARIO setup {k}={setup[k]!r}, expected x|y numbers")
        if "route" in setup and not (setup["route"].isdigit() and int(setup["route"]) >= 1):
            errors.append(f"SCENARIO setup route={setup['route']!r}, expected a number from 1")
        if setup.get("invuln") not in (None, "yes", "no"):
            errors.append(f"SCENARIO setup invuln={setup['invuln']!r}, expected yes or no")
    cur, swings, done = None, 0, []  # cur: (line, act, kind) of the open action
    for i, r in acts:
        d = parse_detail(r["detail"] or "")
        act, kind, phase, result = d.get("act"), d.get("kind"), d.get("phase"), d.get("result")
        where = f"line {i}: PLAYER_ACTION"
        if r["npc_id"] != "Player":
            errors.append(f"{where} npc_id {r['npc_id']!r}, expected Player")
        if act not in ACTS:
            errors.append(f"{where} act={act!r}, expected one of {', '.join(ACTS)}")
        if not kind:
            errors.append(f"{where} has no kind=")
        if num(d, "x") is None or num(d, "y") is None:
            errors.append(f"{where} has no numeric x= and y=")
        if phase not in ACT_PHASES:
            errors.append(f"{where} phase={phase!r}, expected one of {', '.join(ACT_PHASES)}")
            continue
        if phase != "end" and result is not None:
            errors.append(f"{where} phase={phase} has result={result!r} (only an end has one)")
        if phase == "start":
            if cur is not None:
                errors.append(f"{where} start of {act} {kind} while {cur[1]} {cur[2]} (line "
                              f"{cur[0]}) is still open")
            cur, swings = (i, act, kind), 0
            continue
        if cur is None or (act, kind) != cur[1:]:
            errors.append(f"{where} {phase} of {act} {kind} without its open start")
            continue
        if phase == "swing":
            swings += 1
            if act != "Attack":
                errors.append(f"{where} swing in a {act} action")
            if d.get("n") != str(swings):
                errors.append(f"{where} swing n={d.get('n')!r}, expected {swings}")
            if not r["target_id"]:
                errors.append(f"{where} swing without target_id")
            continue
        if act in ACT_RESULTS and result not in ACT_RESULTS[act]:
            errors.append(f"{where} {act} result={result!r}, expected one of "
                          f"{', '.join(ACT_RESULTS[act])}")
        if num(d, "took") is None:
            errors.append(f"{where} end has no numeric took=")
        if kind in ("show", "hide") and result in V6_RESULTS:
            warnings.append(f"V6: line {i}: the stand-in's {kind} ended result={result}")
        done.append(f"{kind} {act} {result}" + (f" ({swings} swings)" if act == "Attack" else ""))
        cur = None
    if cur is not None:
        counts["notes"].append(f"stand-in: {cur[1]} {cur[2]} (line {cur[0]}) still open at the "
                               f"end of the log")
    if setup:
        counts["notes"].append(f"stand-in: route={setup.get('route')}, invuln={setup.get('invuln')}; "
                               + ", ".join(done))


def parse_detail(detail):
    """'a=1;b=x' -> {'a': '1', 'b': 'x'}; a part without '=' maps to ''."""
    out = {}
    for part in detail.split(";"):
        if part:
            k, _, v = part.partition("=")
            out[k.strip()] = v.strip()
    return out


def gone_target(r, detail):
    """T35 fix: the target_id whose actor was destroyed (player pawn replaced, key 1),
    from INVALID_TARGET why=gone, TOKEN_RELEASED reason=target_gone or ENGAGE_END
    reason=target_gone; None for any other row. A later actor with the same id is a
    new actor: its health, death and engagement start fresh."""
    rec = r["record"]
    if ((rec == "INVALID_TARGET" and detail.get("why") == "gone")
            or (rec in ("TOKEN_RELEASED", "ENGAGE_END") and detail.get("reason") == "target_gone")):
        return r["target_id"] or None
    return None


def param(params, npc, key):
    """Float value of key in npc's PARAMS row, or None if missing."""
    try:
        return float(params[npc][key])
    except (KeyError, ValueError):
        return None


def num(d, key):
    """Float value of key in a parsed detail dict, or None if missing/not a number."""
    try:
        return float(d[key])
    except (KeyError, ValueError):
        return None


def check(path, events, states, allowed, breaking, tol=0.001, dwell=False, vtable=None):
    errors, warnings = [], []
    counts = {"STATE_INIT": 0, "STATE_CHANGE": 0, "ILLEGAL_TRANSITION": 0,
              "lose_checked": 0, "search_checked": 0, "DAMAGE": 0, "DEATH": 0,
              "attack_checked": 0, "cooldown_checked": 0, "token_rows": 0, "notes": []}
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        if missing:
            return [f"header is missing columns: {missing}"], [], 0, counts
        rows = list(reader)
    if not rows:
        return ["no rows after the header"], [], 0, counts
    if rows[0]["record"] != "RUN_START":
        errors.append(f"first row is {rows[0]['record']!r}, not RUN_START")
    if rows[-1]["record"] != "RUN_END":
        warnings.append("last row is not RUN_END (run stopped early or crashed?)")
    run_ids = {r["run_id"] for r in rows}
    if len(run_ids) != 1:
        errors.append(f"more than one run_id in the file: {sorted(run_ids)}")
    prev_seq, prev_t = None, None
    current = {}  # npc_id -> last state written by STATE_INIT or STATE_CHANGE
    params = {}  # npc_id -> PARAMS detail as a dict (T20 timing checks)
    lost_at = {}  # npc_id -> time_s of last SIGHT_LOST, None after SIGHT_GAINED
    search_at = {}  # npc_id -> time_s the NPC entered Search
    attacked_chase = {}  # npc_id -> time_s of > Chase with reason attacked;..., cleared by SIGHT_GAINED (T27)
    ally_spotted = {}  # npc_id -> time_s of EVENT_POSTED ENEMY_SEEN ally_spotted (T30: joined an ally's chase unseen)
    health = {}  # npc_id -> (health, time_s, line) of its last DAMAGE row (T24)
    died = {}  # npc_id -> (time_s, line) of its DEATH row
    dead_state = {}  # npc_id -> line of its STATE_CHANGE > Dead, None while expected
    hit_at = {}  # npc_id -> time_s of its last EVENT_ACCEPTED HIT/STAGGERED (T27)
    wait_at = {}  # npc_id -> time_s of its last Attack > WaitCircle (T27)
    wait_from = {}  # npc_id -> from_state of its last > WaitCircle (T28)
    zero_hp = {}  # npc_id -> line of its health 0 DAMAGE row (T27)
    died_post = {}  # npc_id -> line of EVENT_POSTED DIED after its DEATH, None while expected
    died_strict = any(r["record"] == "EVENT_POSTED" and r["event"] == "DIED" for r in rows)
    died_issues = errors if died_strict else warnings
    for i, r in enumerate(rows, start=2):  # line 1 is the header
        where = f"line {i}"
        if len(r) != len(REQUIRED) or None in r:
            errors.append(f"{where}: wrong number of cells (a comma in detail?)")
            continue
        try:
            seq = int(r["seq"])
            t = float(r["time_s"])
        except ValueError:
            errors.append(f"{where}: seq or time_s is not a number")
            continue
        if prev_seq is not None and seq != prev_seq + 1:
            errors.append(f"{where}: seq jumps from {prev_seq} to {seq}")
        if prev_t is not None and t < prev_t:
            errors.append(f"{where}: time_s goes backwards")
        prev_seq, prev_t = seq, t
        rec = r["record"]
        if rec not in RECORDS:
            errors.append(f"{where}: unknown record {rec!r}")
        if r["event"] and r["event"] not in events:
            errors.append(f"{where}: unknown event {r['event']!r}")
        if r["event"] and not r["priority"]:
            errors.append(f"{where}: event without priority")
        for c in ("from_state", "to_state"):
            if r[c] and r[c] not in states:
                errors.append(f"{where}: unknown {c} {r[c]!r}")
        if r["role"] and r["role"] not in ROLES:
            errors.append(f"{where}: unknown role {r['role']!r}")

        # State checks (T19)
        npc, frm, to = r["npc_id"], r["from_state"], r["to_state"]
        detail = parse_detail(r["detail"])
        gone = gone_target(r, detail)
        if gone and gone not in current:  # T35 fix: a replaced pawn (not an NPC with states)
            health.pop(gone, None)
            died.pop(gone, None)
            zero_hp.pop(gone, None)
        if rec == "PARAMS" and npc:
            params[npc] = detail
        elif rec == "EVENT_POSTED" and npc and "ally_spotted" in detail:
            ally_spotted[npc] = t
        elif rec == "PERCEPTION" and npc:
            if "SIGHT_LOST" in detail:
                lost_at[npc] = t
            elif "SIGHT_GAINED" in detail:
                lost_at[npc] = None
                attacked_chase.pop(npc, None)
        if rec in counts:
            counts[rec] += 1

        # Damage and death checks (T24)
        if rec == "PERCEPTION" and npc in died:
            warnings.append(f"{where}: PERCEPTION for {npc} after its DEATH (line {died[npc][1]})")
        elif rec == "DAMAGE":
            amount, hp, hp_max = num(detail, "amount"), num(detail, "health"), num(detail, "max")
            if not npc:
                errors.append(f"{where}: DAMAGE without npc_id")
            elif None in (amount, hp, hp_max):
                errors.append(f"{where}: DAMAGE for {npc} needs numeric amount, health and max "
                              f"in detail, got {r['detail']!r}")
            else:
                if npc in died:
                    errors.append(f"{where}: DAMAGE for {npc} after its DEATH (line {died[npc][1]})")
                causer = r["target_id"]
                if causer in died and causer in current:
                    errors.append(f"{where}: DAMAGE caused by {causer} after its DEATH "
                                  f"(line {died[causer][1]}): dead NPCs never attack")
                if hp <= 0.01 and npc not in zero_hp:
                    zero_hp[npc] = i
                before = health[npc][0] if npc in health else hp_max
                expected = max(before - amount, 0.0)
                if abs(hp - expected) > 0.01:
                    errors.append(f"{where}: {npc} health {hp:g} after DAMAGE, expected {expected:g} "
                                  f"({before:g} - {amount:g}, clamped at 0)")
                health[npc] = (hp, t, i)
        elif rec == "DEATH":
            if not npc:
                errors.append(f"{where}: DEATH without npc_id")
            elif npc in died:
                errors.append(f"{where}: second DEATH for {npc} (first at line {died[npc][1]})")
            else:
                last = health.get(npc)
                if last is None:
                    errors.append(f"{where}: DEATH for {npc} without a DAMAGE row before it")
                elif last[0] > 0.01:
                    errors.append(f"{where}: DEATH for {npc}, but its last DAMAGE row (line {last[2]}) "
                                  f"has health {last[0]:g}, not 0")
                elif abs(t - last[1]) > tol:
                    warnings.append(f"{where}: DEATH for {npc} at time_s {t}, not the same time_s as "
                                    f"its health 0 DAMAGE row (line {last[2]}, time_s {last[1]})")
                died[npc] = (t, i)
                if npc in current:
                    dead_state[npc] = None
                    died_post[npc] = None
        elif rec == "EVENT_POSTED" and r["event"] in ("HIT", "STAGGERED", "ATTACKED") and npc in zero_hp:
            errors.append(f"{where}: EVENT_POSTED {r['event']} for {npc} after its health 0 DAMAGE "
                          f"row (line {zero_hp[npc]}); a lethal hit posts only DIED")
        elif rec == "EVENT_POSTED" and r["event"] == "DIED" and npc in died_post:
            if died_post[npc] is None and abs(t - died[npc][0]) <= tol:
                died_post[npc] = i
            else:
                errors.append(f"{where}: EVENT_POSTED DIED for {npc} not at the time_s of its DEATH "
                              f"(line {died[npc][1]}) or posted twice")
        elif rec == "EVENT_ACCEPTED" and r["event"] in ("HIT", "STAGGERED") and npc:
            hit_at[npc] = t
        elif rec in ("STATE_CHANGE", "ILLEGAL_TRANSITION") and npc in dead_state:
            if dead_state[npc] is not None:
                errors.append(f"{where}: {npc} state row after Dead (npc died at line {died[npc][1]})")
            elif rec == "STATE_CHANGE" and to == "Dead" and abs(t - died[npc][0]) <= tol:
                dead_state[npc] = i
                if died_post.get(npc) is None:
                    died_issues.append(f"{where}: {npc} > Dead without EVENT_POSTED DIED after its "
                                       f"DEATH (line {died[npc][1]})")
                if r["event"] != "DIED":
                    died_issues.append(f"{where}: {npc} > Dead has event {r['event']!r}, not DIED")
            else:
                errors.append(f"{where}: {npc} after DEATH, expected STATE_CHANGE > Dead "
                              f"at time_s {died[npc][0]}")
                if rec == "STATE_CHANGE" and to == "Dead":
                    dead_state[npc] = i  # reported once; later rows count as "after Dead"

        if rec == "STATE_INIT":
            if not npc or not to or frm:
                errors.append(f"{where}: STATE_INIT needs npc_id and to_state, and no from_state")
            elif npc in current:
                errors.append(f"{where}: second STATE_INIT for {npc}")
            else:
                current[npc] = to
        elif rec in ("STATE_CHANGE", "ILLEGAL_TRANSITION"):
            if not (frm and to):
                errors.append(f"{where}: {rec} without from_state/to_state")
                continue
            if not npc:
                errors.append(f"{where}: {rec} without npc_id")
                continue
            if npc not in current:
                warnings.append(f"{where}: {rec} for {npc} before its STATE_INIT")
            elif frm != current[npc]:
                errors.append(f"{where}: {npc} {rec} from {frm}, but its last state was {current[npc]}")
            if rec == "STATE_CHANGE":
                if (frm, to) not in allowed:
                    errors.append(f"{where}: {npc} {frm} > {to} is not in DT_AllowedTransitions")
                current[npc] = to
                # Timing checks (T20)
                if frm == "Chase" and to == "Search" and detail.get("reason") in ("stuck_fallback",
                                                                                  "target_invalid"):
                    attacked_chase.pop(npc, None)  # T34/T35: a watchdog gave up, not a lost target
                elif frm == "Chase" and to == "Search":
                    counts["lose_checked"] += 1
                    t_lose = param(params, npc, "T_lose")
                    lost = lost_at.get(npc)
                    unseen = attacked_chase.pop(npc, None)
                    if unseen is not None and (lost is None or unseen > lost):
                        lost = unseen  # T27 step 15c: attacked, never saw the attacker
                    if t_lose is None:
                        errors.append(f"{where}: {npc} Chase > Search, but no T_lose in its PARAMS row")
                    elif lost is None:
                        errors.append(f"{where}: {npc} Chase > Search without a SIGHT_LOST "
                                      f"(after the last SIGHT_GAINED) before it")
                    elif t - lost < t_lose - tol:
                        errors.append(f"{where}: {npc} Chase > Search {t - lost:.3f} s after "
                                      f"SIGHT_LOST, less than T_lose {t_lose}")
                if frm == "Search" and to in ("Patrol", "HoldPost")                         and detail.get("reason") == "search_timeout":
                    counts["search_checked"] += 1
                    t_search = param(params, npc, "T_search")
                    entered = search_at.get(npc)
                    if t_search is None:
                        errors.append(f"{where}: {npc} Search > {to}, but no T_search in its PARAMS row")
                    elif entered is None:
                        errors.append(f"{where}: {npc} Search > {to} search_timeout, but no Search entry seen")
                    elif t - entered < t_search - tol:
                        errors.append(f"{where}: {npc} Search > {to} search_timeout {t - entered:.3f} s "
                                      f"after entering Search, less than T_search {t_search}")
                    elif t - entered > t_search + SEARCH_JITTER + tol:
                        errors.append(f"{where}: {npc} Search > {to} search_timeout {t - entered:.3f} s "
                                      f"after entering Search, more than T_search {t_search} + {SEARCH_JITTER}")
                if to == "Search":
                    search_at[npc] = t
                if to == "Chase" and detail.get("reason", "").startswith("attacked"):
                    attacked_chase[npc] = t
                elif to == "Chase" and ally_spotted.get(npc) is not None and t - ally_spotted[npc] <= tol:
                    attacked_chase[npc] = t  # T30: joined an ally's chase without seeing the target
                elif to != "Chase":
                    attacked_chase.pop(npc, None)
                # Attack checks (T27)
                if to == "Attack":
                    counts["attack_checked"] += 1
                    if r["event"] in ("HIT", "STAGGERED"):
                        errors.append(f"{where}: {npc} {frm} > Attack with event {r['event']}")
                    if npc in hit_at:
                        stagger = param(params, npc, "StaggerTime")
                        if stagger is None:
                            errors.append(f"{where}: {npc} > Attack after a HIT/STAGGERED, but no "
                                          f"StaggerTime in its PARAMS row")
                        elif t - hit_at[npc] < stagger - tol:
                            errors.append(f"{where}: {npc} > Attack {t - hit_at[npc]:.3f} s after its "
                                          f"last accepted HIT/STAGGERED, less than StaggerTime {stagger}")
                if frm == "WaitCircle" and to == "Attack":
                    counts["cooldown_checked"] += 1
                    cooldown = param(params, npc, "AttackCooldown")
                    if cooldown is None:
                        errors.append(f"{where}: {npc} WaitCircle > Attack, but no AttackCooldown "
                                      f"in its PARAMS row")
                    elif npc not in wait_at:
                        if wait_from.get(npc) == "Attack":
                            errors.append(f"{where}: {npc} WaitCircle > Attack without an "
                                          f"Attack > WaitCircle before it")
                        else:
                            counts["cooldown_checked"] -= 1  # T28: first attack after no_token
                    elif t - wait_at[npc] < cooldown - tol:
                        errors.append(f"{where}: {npc} WaitCircle > Attack {t - wait_at[npc]:.3f} s "
                                      f"after Attack > WaitCircle, less than AttackCooldown {cooldown}")
                if frm == "Attack" and to == "WaitCircle":
                    wait_at[npc] = t
                if to == "WaitCircle":
                    wait_from[npc] = frm
            elif (frm, to) in allowed:
                errors.append(f"{where}: {npc} ILLEGAL_TRANSITION {frm} > {to} is an allowed row")
    version, flags = version_checks(path, rows, vtable, errors, warnings, counts)
    harness_checks(path, rows, errors, warnings, counts)
    standin_checks(rows, errors, warnings, counts)
    # T36 layer gating: a rule of a layer whose flag is off in RUN_START is not an
    # error; it is reported as an INFO line "<version>: ..." instead. Logs from
    # before T36 (flags None) are judged with every layer on.
    gated = []

    def sink(key, base):
        return gated if flags is not None and not flags[key] else base

    token_checks(rows, errors, warnings, counts, tol)
    circle_checks(rows, params, errors, counts, tol)
    combat_feel_checks(rows, params, errors, warnings, counts, tol,
                       sink("commit", errors), sink("commit", warnings))
    alarm_checks(rows, params, errors, counts, tol, sink("arb", errors))
    commitment_checks(rows, params, breaking, sink("commit", errors), counts)
    dwell_checks(rows, params, breaking, sink("dwell", errors), counts, tol, dwell)
    recovery_checks(rows, params, sink("recov", errors), counts, tol)
    stuck_checks(rows, params, errors, warnings, counts, tol)
    target_checks(rows, flags, version, errors, warnings, counts, tol)
    sight_checks(rows, params, errors, counts, tol)
    for npc, line in dead_state.items():
        if line is None:
            errors.append(f"end of file: {npc} died at line {died[npc][1]} but never got "
                          f"STATE_CHANGE > Dead")
    for npc, line in died_post.items():
        if line is None and dead_state.get(npc) is None:
            died_issues.append(f"end of file: {npc} died at line {died[npc][1]} but no "
                               f"EVENT_POSTED DIED followed")
    off = [k for k in ("arb", "commit", "dwell", "recov") if flags is not None and not flags[k]]
    for x in gated:
        counts["notes"].append(f"{version.lower()}: (layer off: {','.join(off)}) {x}")
    return errors, warnings, len(rows), counts


def token_checks(rows, errors, warnings, counts, tol):
    """T28 attack-token checks, on the rows in file order (line = index + 2).
    Logs without any TOKEN row (before T28) are skipped, so old runs still pass."""
    if not any(r["record"] in TOKEN_RECORDS for r in rows):
        return
    holders = {}  # target_id -> {npc_id: time_s of its last GRANTED or RENEWED (T28a)}
    hold_start = {}  # (target_id, npc_id) -> (grant time_s, renewals) for the hold report
    longest_hold = None  # (seconds, npc_id, renewals, line) of the longest finished hold
    state = {}  # npc_id -> last state (STATE_INIT / STATE_CHANGE)
    died = {}  # npc_id -> time_s of its DEATH row
    pending_dead = {}  # npc_id -> (time_s, line) waiting for TOKEN_RELEASED reason=dead
    lost_in_attack = set()  # NPCs whose token was taken away while in Attack
    lost_target_info = []  # T35 fix: tokens taken back in Attack because the target died or was replaced
    released_at = {}  # npc_id -> (time_s, reason) of its last TOKEN_RELEASED
    leases_on = {}  # target_id -> leases flag from its last TOKEN row
    lease_len = {}  # target_id -> lease from its last TOKEN_GRANTED row
    max_waited, denied_never = None, {}

    def holds(npc):
        return any(npc in h for h in holders.values())

    for i, r in enumerate(rows, start=2):
        where = f"line {i}"
        try:
            t = float(r["time_s"])
        except (TypeError, ValueError):
            continue
        rec, npc, tgt = r["record"], r["npc_id"], r["target_id"]
        detail = parse_detail(r["detail"] or "")
        gone = gone_target(r, detail)
        if gone and gone not in state:  # T35 fix: the replaced pawn's death no longer counts
            died.pop(gone, None)
        for n, (td, line) in list(pending_dead.items()):
            if t > td + tol:
                errors.append(f"line {line}: {n} DEATH while holding a token, but no TOKEN_RELEASED "
                              f"reason=dead at the same time_s")
                del pending_dead[n]
        if rec in ("STATE_INIT", "STATE_CHANGE"):
            frm, to = r["from_state"], r["to_state"]
            if rec == "STATE_CHANGE" and npc:
                if to == "Attack" and not holds(npc):
                    errors.append(f"{where}: {npc} {frm} > Attack without holding a token")
                if frm == "Attack" and to == "WaitCircle":
                    rel = released_at.get(npc)
                    ok = (rel is not None and abs(rel[0] - t) <= tol
                          and rel[1] in ("attack_done", "attack_interrupted", "approach_failed",
                                         "target_unreachable"))
                    if not ok and npc not in lost_in_attack:
                        errors.append(f"{where}: {npc} Attack > WaitCircle without TOKEN_RELEASED "
                                      f"attack_done/attack_interrupted at the same time_s")
                if frm == "Attack":
                    lost_in_attack.discard(npc)
            if npc:
                state[npc] = to
            continue
        if rec == "DEATH" and npc:
            died[npc] = t
            if any(npc in h and leases_on.get(tg, True) for tg, h in holders.items()):
                pending_dead[npc] = (t, i)
            continue
        if rec not in TOKEN_RECORDS:
            continue
        counts["token_rows"] += 1
        h_row, m_row = num(detail, "holders"), num(detail, "max")
        if not tgt:
            errors.append(f"{where}: {rec} without target_id")
            continue
        if h_row is None or m_row is None or detail.get("leases") not in ("on", "off"):
            errors.append(f"{where}: {rec} needs numeric holders and max and leases=on|off in "
                          f"detail, got {r['detail']!r}")
            continue
        leases_on[tgt] = detail["leases"] == "on"
        reason = detail.get("reason", "")
        if not npc and not (rec == "TOKEN_EXPIRED" and reason == "holder_dead"):
            errors.append(f"{where}: {rec} without npc_id (allowed only for TOKEN_EXPIRED "
                          f"reason=holder_dead)")
        # T36: with leases=off a dead holder keeps its token until the target goes
        # (level reload, player replaced) or dies; that release is then correct.
        kept = (rec == "TOKEN_RELEASED" and detail["leases"] == "off"
                and reason in ("target_gone", "target_dead"))
        if npc in died and not kept and not (rec == "TOKEN_RELEASED" and reason == "dead"
                                             and abs(t - died[npc]) <= tol):
            errors.append(f"{where}: {rec} for {npc} after its DEATH")
        if rec == "TOKEN_GRANTED" and tgt in died:
            errors.append(f"{where}: TOKEN_GRANTED on target {tgt} after its DEATH")
        hs = holders.setdefault(tgt, {})
        if rec == "TOKEN_GRANTED":
            if npc in hs:
                errors.append(f"{where}: TOKEN_GRANTED to {npc}, which already holds on {tgt}")
            hs[npc] = t
            hold_start[(tgt, npc)] = (t, 0)
            w, lease = num(detail, "waited"), num(detail, "lease")
            if w is not None:
                max_waited = w if max_waited is None else max(max_waited, w)
            if lease is not None:
                lease_len[tgt] = lease
            denied_never.pop(npc, None)
        elif rec in ("TOKEN_RELEASED", "TOKEN_EXPIRED"):
            if npc and npc not in hs:
                errors.append(f"{where}: {rec} for {npc}, which holds no token on {tgt}")
            if npc:
                hs.pop(npc, None)
                start = hold_start.pop((tgt, npc), None)
                if start is not None and (longest_hold is None or t - start[0] > longest_hold[0]):
                    longest_hold = (t - start[0], npc, start[1], i)
            else:  # holder_dead with an empty id: the holder actor was destroyed
                gone = [n for n in hs if n in died]
                if gone:
                    hs.pop(gone[0])
            if rec == "TOKEN_RELEASED":
                released_at[npc] = (t, reason)
                if reason == "dead":
                    pending_dead.pop(npc, None)
            if npc and state.get(npc) == "Attack" and reason not in ("attack_done", "attack_interrupted",
                                                                       "approach_failed", "target_unreachable"):
                lost_in_attack.add(npc)
                if reason in ("target_dead", "target_gone"):
                    # T35 fix: the target died or was replaced; the token system takes all
                    # tokens back at once, so this is expected (INFO, not a warning)
                    lost_target_info.append(f"{npc} line {i} ({reason})")
                else:
                    warnings.append(f"{where}: {npc} lost its token ({rec} reason={reason}) while still "
                                    f"in Attack")
        elif rec == "TOKEN_RENEWED":
            # T28a: a swing renews its lease; the stale-token rule then measures
            # the lease from this row. Renewing a token the NPC does not hold is an error.
            if npc not in hs:
                errors.append(f"{where}: TOKEN_RENEWED for {npc}, which holds no token on {tgt}")
            else:
                hs[npc] = t
                start = hold_start.get((tgt, npc))
                if start is not None:
                    hold_start[(tgt, npc)] = (start[0], start[1] + 1)
        elif rec == "TOKEN_DENIED":
            denied_never.setdefault(npc, i)
            lease = lease_len.get(tgt)
            if detail["leases"] == "on" and lease is not None:
                for holder, g in hs.items():
                    if t - g > lease + tol:
                        errors.append(f"{where}: stale token: TOKEN_DENIED on {tgt} while {holder}'s "
                                      f"lease is {t - g:.3f} s old (lease {lease:g})")
        if len(hs) != int(h_row):
            errors.append(f"{where}: {tgt} has {len(hs)} holders by the log, but the row says "
                          f"holders={h_row:g}")
        if len(hs) > m_row:
            errors.append(f"{where}: {tgt} has {len(hs)} holders, more than max={m_row:g}")
    for n, (td, line) in pending_dead.items():
        errors.append(f"line {line}: {n} DEATH while holding a token, but no TOKEN_RELEASED reason=dead")
    if counts["token_rows"]:
        if lost_target_info:
            counts["notes"].append("tokens: taken back in Attack because the target died or was replaced "
                                   "(expected, T35): " + ", ".join(lost_target_info))
        if max_waited is not None:
            counts["notes"].append(f"fairness: largest waited={max_waited:g} s")
        if longest_hold is not None:
            counts["notes"].append(f"holds: longest token hold {longest_hold[0]:.3f} s by {longest_hold[1]} "
                                   f"with {longest_hold[2]} renewals (released line {longest_hold[3]}); "
                                   f"no limit set (T40)")
        if denied_never:
            counts["notes"].append("fairness: denied and never granted afterwards: "
                                   + ", ".join(f"{n} (first denied line {l})"
                                               for n, l in sorted(denied_never.items())))


def circle_checks(rows, params, errors, counts, tol):
    """T29 wait/circle checks, on the rows in file order (line = index + 2).
    Only files with at least one STATE_CHANGE > WaitCircle that has dist= in its
    detail are checked (logs from before T29 still pass)."""
    if not any(r["record"] == "STATE_CHANGE" and r["to_state"] == "WaitCircle"
               and "dist=" in (r["detail"] or "") for r in rows):
        return
    counts["circle_checked"] = 0
    died = {}  # actor id -> time_s of its DEATH row
    target_of = {}  # npc_id -> target= from its last STATE_CHANGE detail
    granted_at = {}  # npc_id -> time_s of its last TOKEN_GRANTED
    denied_at = {}  # npc_id -> time_s of its last TOKEN_DENIED
    released = {}  # npc_id -> (time_s, reason) of its last TOKEN_RELEASED
    attack_end = {}  # npc_id -> time_s of its last Attack > WaitCircle
    wc_enter = {}  # npc_id -> time_s it entered WaitCircle
    frozen, fallback, dead_target_exits = [], {}, 0
    for i, r in enumerate(rows, start=2):
        where = f"line {i}"
        try:
            t = float(r["time_s"])
        except (TypeError, ValueError):
            continue
        rec, npc = r["record"], r["npc_id"]
        detail = parse_detail(r["detail"] or "")
        if rec == "DEATH" and npc:
            died[npc] = t
        elif rec == "TOKEN_GRANTED" and npc:
            granted_at[npc] = t
        elif rec == "TOKEN_DENIED" and npc:
            denied_at[npc] = t
        elif rec in ("TOKEN_RELEASED", "TOKEN_EXPIRED") and npc:
            released[npc] = (t, detail.get("reason", "") if rec == "TOKEN_RELEASED" else "expired")
        elif rec == "NOTE" and "fallback_due" in detail:
            why = detail.get("why", "?")
            fallback[why] = fallback.get(why, 0) + 1
        if rec != "STATE_CHANGE" or not npc:
            continue
        frm, to = r["from_state"], r["to_state"]
        reason = detail.get("reason", "")
        if "target" in detail:
            target_of[npc] = detail["target"]
        dist = num(detail, "dist")
        engage = param(params, npc, "EngageRadius")
        # Engage distance: decisions at EngageRadius (+1 cm for rounding)
        if frm == "Chase" and to in ("Attack", "WaitCircle") and dist is not None:
            counts["circle_checked"] += 1
            if engage is None:
                errors.append(f"{where}: {npc} Chase > {to} with dist=, but no EngageRadius in its PARAMS row")
            elif dist > engage + 1.0:
                errors.append(f"{where}: {npc} Chase > {to} at dist {dist:g}, above EngageRadius {engage:g}")
        if frm == "WaitCircle" and to == "Chase" and reason == "target_left_range" and dist is not None:
            counts["circle_checked"] += 1
            tgt = target_of.get(npc)
            if tgt in died and died[tgt] <= t + tol:
                dead_target_exits += 1  # target dead: not a range exit (T35 re-targeting)
            elif engage is not None and dist <= engage:
                errors.append(f"{where}: {npc} WaitCircle > Chase target_left_range at dist {dist:g}, "
                              f"not above EngageRadius {engage:g}")
        # No token, no attack, after a refusal
        if frm == "Chase" and to == "WaitCircle" and reason == "no_token":
            counts["circle_checked"] += 1
            d, g = denied_at.get(npc), granted_at.get(npc)
            same = d is not None and abs(d - t) <= tol
            waiting = d is not None and (g is None or d > g)
            if not (same or waiting):
                errors.append(f"{where}: {npc} Chase > WaitCircle no_token without a TOKEN_DENIED "
                              f"at the same time_s and not waiting in the queue")
        # Cooldown entry
        if frm == "Chase" and to == "WaitCircle" and reason == "cooldown":
            counts["circle_checked"] += 1
            cooldown, last = param(params, npc, "AttackCooldown"), attack_end.get(npc)
            if cooldown is None or last is None:
                errors.append(f"{where}: {npc} Chase > WaitCircle cooldown without an earlier "
                              f"Attack > WaitCircle or AttackCooldown in PARAMS")
            elif t - last >= cooldown + tol:
                errors.append(f"{where}: {npc} Chase > WaitCircle cooldown {t - last:.3f} s after its "
                              f"last attack, not less than AttackCooldown {cooldown}")
        # Approach failure
        if frm == "Attack" and to == "WaitCircle" and reason == "approach_failed":
            counts["circle_checked"] += 1
            rel = released.get(npc)
            same = rel and abs(rel[0] - t) <= tol and rel[1] == "approach_failed"
            # token already taken away during the attack (target_dead, lease): nothing left to release
            gone = rel and rel[1] != "approach_failed" and rel[0] >= granted_at.get(npc, float("inf"))
            if not (same or gone):
                errors.append(f"{where}: {npc} Attack > WaitCircle approach_failed without TOKEN_RELEASED "
                              f"approach_failed at the same time_s")
        if frm == "Attack" and to == "WaitCircle":
            attack_end[npc] = t
        # Circling (report only)
        if frm == "WaitCircle" and npc in wc_enter:
            cooldown = param(params, npc, "AttackCooldown")
            stay = t - wc_enter.pop(npc)
            if cooldown is not None and stay > cooldown and detail.get("moves") == "0":
                frozen.append(f"{npc} {stay:.1f} s (left at line {i})")
        if to == "WaitCircle":
            wc_enter[npc] = t
    if frozen:
        counts["notes"].append("circling: WaitCircle stays longer than AttackCooldown with moves=0: "
                               + ", ".join(frozen))
    else:
        counts["notes"].append("circling: no WaitCircle stay longer than AttackCooldown left with moves=0")
    if dead_target_exits:
        counts["notes"].append(f"circling: {dead_target_exits} WaitCircle > Chase target_left_range after "
                               f"the target's DEATH (not range-checked)")
    if fallback:
        counts["notes"].append("fall-back condition: " + ", ".join(f"why={k}: {v}" for k, v in sorted(fallback.items())))


def combat_feel_checks(rows, params, errors, warnings, counts, tol, commit_errors=None, commit_warnings=None):
    """Task A-C, T29b, T31 (early) and attack-queue checks, on the rows in file
    order (line = index + 2). Each rule only fires on rows that the newer build
    writes (end=, ENGAGED, QUEUE_POS, ...), so older logs still pass. Limits
    (BurstPattern, EngageExtraBursts) are read from the NPC's PARAMS row; no
    evaluation threshold is set here (T40). The committed-attack rules go to
    commit_errors/commit_warnings (T36: INFO when commit=off)."""
    commit_errors = errors if commit_errors is None else commit_errors
    commit_warnings = warnings if commit_warnings is None else commit_warnings
    state = {}  # npc_id -> last state
    died = {}  # npc_id -> time_s of its DEATH row
    damage_at = {}  # (npc_id, time_s rounded) -> causer, from DAMAGE rows
    engaged = {}  # target_id -> (npc_id, ENGAGED first time_s)
    extra = {}  # npc_id -> engaged_extra renewals in its current Attack stay
    queue = {}  # npc_id -> last QUEUE_POS pos
    hit_accepted = {}  # npc_id -> (event id, time_s, line) of a HIT accepted while in Attack
    not_first, grants_with_queue = 0, 0
    exits, settles, shuffles, prefr = 0, 0, 0, {}
    seen = False
    # Committed-attack rules only for logs of the T31 build (they write QUEUE_POS
    # or EVENT_CLEARED reason=committed); older logs staggered NPCs in Attack.
    t31 = any(r["record"] == "QUEUE_POS" or (r["record"] == "EVENT_CLEARED" and "reason=committed" in (r["detail"] or ""))
              for r in rows)
    # T33: a STAGGERED event may interrupt an attack; recovery_checks judges it there.
    t33 = any(r["record"] == "RECOVERY_START" for r in rows)
    for i, r in enumerate(rows, start=2):
        where = f"line {i}"
        try:
            t = float(r["time_s"])
        except (TypeError, ValueError):
            continue
        rec, npc, tgt = r["record"], r["npc_id"], r["target_id"]
        detail = parse_detail(r["detail"] or "")
        if rec == "INVALID_TARGET" and detail.get("why") == "gone" and tgt:
            # T35 fix: the target actor was replaced; its engagement ended with it
            # (logs before the fix have no ENGAGE_END reason=target_gone)
            engaged.pop(tgt, None)
        if rec == "DEATH" and npc:
            died[npc] = t
            queue.pop(npc, None)
        elif rec == "DAMAGE" and npc:
            damage_at[(npc, round(t, 3))] = tgt
        elif rec in ("STATE_INIT", "STATE_CHANGE") and npc:
            frm, to = r["from_state"], r["to_state"]
            if to == "Attack":
                extra[npc] = 0
            if rec == "STATE_CHANGE" and frm == "Attack" and "end" in detail:
                seen = True
                hits, burst = num(detail, "hits"), num(detail, "burst")
                end = detail.get("end", "")
                pr = params.get(npc, {})
                pattern = [p for p in (pr.get("BurstPattern", "") or "").split("|") if p]
                # the first burst build wrote BurstPattern with commas, which the logger turned
                # into ';' (PARAMS then has bare digit keys); skip the bound for those logs
                legacy = any(k.isdigit() for k in pr)
                top = max((float(p) for p in pattern), default=None) if pattern and not legacy else None
                if hits is None or burst is None:
                    errors.append(f"{where}: {npc} Attack > {to} with end= but no numeric hits/burst")
                else:
                    if hits > burst:
                        errors.append(f"{where}: {npc} burst has hits={hits:g} above burst={burst:g}")
                    if end == "done" and hits < 1:
                        errors.append(f"{where}: {npc} burst end=done with hits={hits:g}")
                    if top is not None and burst > top:
                        errors.append(f"{where}: {npc} burst={burst:g} above the largest BurstPattern value {top:g}")
                if t31 and not t33 and detail.get("reason") == "attack_interrupted":
                    commit_warnings.append(f"{where}: {npc} attack_interrupted although attacks are committed (T31); "
                                    f"end={end}")
            if rec == "STATE_CHANGE" and frm == "WaitCircle" and "settles" in detail:
                exits += 1
                settles += int(num(detail, "settles") or 0)
                shuffles += int(num(detail, "shuffles") or 0)
                if num(detail, "prefr") is not None:
                    prefr.setdefault(npc, set()).add(num(detail, "prefr"))
            state[npc] = to
            continue
        elif t31 and rec == "EVENT_ACCEPTED" and npc and r["event"] in ("HIT", "STAGGERED") and state.get(npc) == "Attack":
            if r["event"] == "STAGGERED" and t33:
                pass
            elif r["event"] == "STAGGERED":
                commit_errors.append(f"{where}: {npc} STAGGERED while in Attack (attacks are committed, T31)")
            else:
                hit_accepted[npc] = (detail.get("id"), t, i)
        elif rec == "EVENT_CLEARED" and npc in hit_accepted:
            hid, ht, hl = hit_accepted[npc]
            if detail.get("id") == hid:
                if detail.get("reason") != "committed" or abs(t - ht) > tol:
                    commit_errors.append(f"line {hl}: {npc} HIT in Attack not cleared as committed at the same time_s "
                                  f"(got reason={detail.get('reason')} at line {i})")
                hit_accepted.pop(npc)
        elif rec == "ENGAGED":
            seen = True
            causer = damage_at.get((npc, round(t, 3)))
            if causer != "Player":
                errors.append(f"{where}: ENGAGED {npc} without a DAMAGE by Player at the same time_s")
            cur = engaged.get(tgt)
            if cur and cur[0] != npc:
                errors.append(f"{where}: ENGAGED {npc} while {cur[0]} is still engaged on {tgt} "
                              f"(needs ENGAGE_END replaced first)")
            if not cur or cur[0] != npc:
                engaged[tgt] = (npc, t)
        elif rec == "ENGAGE_END":
            cur = engaged.get(tgt)
            if not cur and detail.get("reason") == "target_gone":
                pass  # T35 fix: written when the target actor is destroyed; nothing open to close
            elif not cur or cur[0] != npc:
                errors.append(f"{where}: ENGAGE_END {npc}, which is not the engaged NPC on {tgt}")
            else:
                emax = param(params, npc, "EngageMax")
                if emax is not None and t - cur[1] > emax + 1.0 + tol:
                    # ENGAGE_END is written when the token system next runs, so it can come a little late
                    warnings.append(f"{where}: {npc} engaged {t - cur[1]:.2f} s, more than EngageMax {emax:g} "
                                    f"plus 1 s check delay")
                engaged.pop(tgt, None)
        elif rec == "TOKEN_GRANTED" and npc:
            if detail.get("prio") == "engaged":
                cur = engaged.get(tgt)
                if not cur or cur[0] != npc:
                    errors.append(f"{where}: prio=engaged for {npc}, which is not the engaged NPC on {tgt}")
            waiting = {n: p for n, p in queue.items() if p > 0}
            if waiting and npc in waiting:
                grants_with_queue += 1
                if waiting[npc] != min(waiting.values()):
                    not_first += 1
            queue.pop(npc, None)
        elif rec == "TOKEN_RENEWED" and npc and detail.get("reason") == "engaged_extra":
            extra[npc] = extra.get(npc, 0) + 1
            cap = param(params, npc, "EngageExtraBursts")
            if cap is not None and extra[npc] > cap:
                errors.append(f"{where}: {npc} {extra[npc]} engaged_extra renewals in one Attack, "
                              f"more than EngageExtraBursts {cap:g}")
        elif rec == "QUEUE_POS" and npc:
            seen = True
            pos = num(detail, "pos")
            if pos is None or pos < 0:
                errors.append(f"{where}: QUEUE_POS for {npc} without pos >= 0")
            if npc in died and t > died[npc] + tol:
                errors.append(f"{where}: QUEUE_POS for {npc} after its DEATH")
            elif pos is not None:
                queue[npc] = int(pos)
    for npc, (hid, ht, hl) in hit_accepted.items():
        commit_errors.append(f"line {hl}: {npc} HIT in Attack never cleared")
    if seen:
        if grants_with_queue:
            counts["notes"].append(f"queue: {not_first} of {grants_with_queue} grants to a queued NPC went to one "
                                   f"that was not number 1 at that moment")
        if exits:
            spread = ", ".join(f"{n} {min(v):g}-{max(v):g}" for n, v in sorted(prefr.items()))
            counts["notes"].append(f"circling: {exits} WaitCircle exits, settles={settles}, shuffles={shuffles}"
                                   + (f"; prefr by NPC (cm): {spread}" if spread else ""))


def gap(d):
    """Minimum time before the group may raise again: dedupe= (or older cooldown=) in ALARM_RAISED."""
    v = num(d, "dedupe")
    return v if v is not None else num(d, "cooldown")


SEARCH_JITTER = 2.0  # T30: Search lasts T_search plus a random 0 to SEARCH_JITTER s


def alarm_checks(rows, params, errors, counts, tol, arb_errors=None):
    """T30 alarm, shout and ally-death checks, on the rows in file order (line =
    index + 2). Only files with at least one ALARM_RAISED or SHOUT row are
    checked, so older logs still pass. R_alarm is read from the PARAMS row.
    The log has no faction column, so role stands in for faction (Defender =
    Uyghur, Ally = Kyrgyz); this breaks when a role can have two factions.
    The engaged rule (an arbiter rule) goes to arb_errors (T36: INFO when arb=off)."""
    arb_errors = errors if arb_errors is None else arb_errors
    if not any(r["record"] in ("ALARM_RAISED", "SHOUT") for r in rows):
        return
    engaged_states = {"Chase", "WaitCircle", "Attack"}
    spots, raised_at, shouts = [], {}, []  # spots: (line, t, npc)
    alarm_rows, groups, died, role, init = [], {}, {}, {}, {}
    deaths, ally_posts = [], {}
    state, posted, accepted, cleared = {}, {}, [], set()
    n_shout = n_nosound = n_alarm = 0
    heard_lag = []
    looks, look_ends, resight_spots = {}, [], []  # T30 look-around: Alert > Search
    for i, r in enumerate(rows, start=2):
        try:
            t = float(r["time_s"])
        except (TypeError, ValueError):
            continue
        rec, npc = r["record"], r["npc_id"]
        d = parse_detail(r["detail"] or "")
        where = f"line {i}"
        if rec == "STATE_INIT" and npc:
            init[npc] = t
            role[npc] = r["role"]
            state[npc] = r["to_state"]
        elif rec == "STATE_CHANGE" and npc:
            frm, to, reason = r["from_state"], r["to_state"], d.get("reason", "")
            if to == "Chase" and reason.startswith("enemy_seen"):
                spots.append((i, t, npc))
            elif to == "Chase" and reason.startswith("enemy_resighted"):
                resight_spots.append((i, t, npc))
            if frm == "Alert" and to == "Search":
                if reason != "spot_reached":
                    errors.append(f"{where}: {npc} Alert > Search with reason {reason!r}, expected spot_reached")
                looks[npc] = t
            elif frm == "Search" and npc in looks:
                look_ends.append((npc, t - looks.pop(npc), reason.split(";")[0] if reason else to))
            if to == "Alert" and reason in ("ALARM", "ALLY_DIED"):
                if frm in engaged_states:
                    errors.append(f"{where}: {npc} {frm} > Alert on {reason} while engaged")
                dist = posted.get((npc, reason))
                rng = param(params, npc, "R_alarm")
                if dist is not None and rng is not None and dist > rng:
                    errors.append(f"{where}: {npc} > Alert on {reason} at dist {dist:g}, above R_alarm {rng:g}")
            if to:
                state[npc] = to
        elif rec == "DEATH" and npc:
            died[npc] = t
            deaths.append((i, t, npc, r["role"]))
        elif rec == "ALARM_RAISED" and npc:
            n_alarm += 1
            alarm_rows.append((i, t, npc, d))
            raised_at.setdefault(npc, []).append(t)
            if npc in died:
                errors.append(f"{where}: ALARM_RAISED by {npc} after its DEATH")
        elif rec == "SHOUT" and npc:
            n_shout += 1
            if d.get("sound") == "no":
                n_nosound += 1
            shouts.append((i, t, npc, d))
            if npc in died:
                errors.append(f"{where}: SHOUT by {npc} after its DEATH")
        elif rec == "EVENT_POSTED" and npc and r["event"] in ("ALARM", "ALLY_DIED"):
            dist = num(d, "dist")
            if dist is not None:
                posted[(npc, r["event"])] = dist
            if r["event"] == "ALLY_DIED":
                ally_posts.setdefault((r["target_id"], npc), []).append(t)
            if d.get("tag") == "Alarm":
                src = r["target_id"]
                prior = [x for x in raised_at.get(src, []) if x <= t + tol]
                if not prior:
                    errors.append(f"{where}: {npc} ALARM heard from {src} without an earlier ALARM_RAISED by it")
                else:
                    heard_lag.append(t - max(prior))
        elif rec == "EVENT_ACCEPTED" and npc and r["event"] in ("ALARM", "ALLY_DIED"):
            accepted.append((i, t, npc, r["event"], d.get("id"), state.get(npc)))
        elif rec == "EVENT_CLEARED" and npc and d.get("reason") == "engaged":
            cleared.add((npc, d.get("id")))
    # Raise rule
    spot_keys = {(npc, round(t, 3)) for _, t, npc in spots}
    seen_group = {}
    for i, t, npc, d in alarm_rows:
        why = d.get("why", "")
        if why == "enemy_seen" and (npc, round(t, 3)) not in spot_keys and not any(
                abs(t - st) <= tol and sn == npc for _, st, sn in spots + resight_spots):
            errors.append(f"line {i}: ALARM_RAISED by {npc} why=enemy_seen without a STATE_CHANGE > Chase enemy_seen at the same time_s")
        g = d.get("group", "")
        if why != "test":
            # T30 (5 Dec): one alarm per spotting moment; a group may raise again once its
            # AlarmDedupe (detail dedupe=, older builds cooldown=) has passed
            if g in seen_group:
                pl, pt, pcd = seen_group[g]
                if pcd is None or t - pt < pcd - tol:
                    errors.append(f"line {i}: second ALARM_RAISED for group {g} {t - pt:.3f} s after line {pl}"
                                  + (f", inside its dedupe {pcd:g} s" if pcd is not None else ""))
                    continue
            seen_group[g] = (i, t, gap(d))
        else:
            seen_group[g] = (i, t, gap(d))  # key C resets the group first
    # Spot shout (never-cut cue)
    for i, t, npc in spots:
        ok = any(sn == npc and abs(st - t) <= tol and sd.get("cue") == "spot" for _, st, sn, sd in shouts)
        if not ok:
            errors.append(f"line {i}: {npc} > Chase enemy_seen without a SHOUT cue=spot at the same time_s")
    for i, t, npc, d in shouts:
        if d.get("marker") == "!!" and not any(rn == npc and abs(rt - t) <= tol for _, rt, rn, _ in alarm_rows):
            errors.append(f"line {i}: SHOUT marker=!! by {npc} without an ALARM_RAISED at the same time_s")
    # Engaged rule: an accepted group event within range for an engaged NPC must be cleared as engaged
    for i, t, npc, ev, eid, st in accepted:
        rng = param(params, npc, "R_alarm")
        dist = posted.get((npc, ev))
        if st in engaged_states and (rng is None or dist is None or dist <= rng) and (npc, eid) not in cleared:
            arb_errors.append(f"line {i}: {npc} in {st} accepted {ev} (id {eid}) without EVENT_CLEARED reason=engaged")
    # Ally death
    for i, t, npc, rl in deaths:
        if npc not in init:
            continue
        for other, ot in init.items():
            if other == npc or role.get(other) != rl:
                continue
            if other in died and died[other] < t - tol:
                continue
            if not any(abs(pt - t) <= tol for pt in ally_posts.get((npc, other), [])):
                errors.append(f"line {i}: DEATH of {npc} without EVENT_POSTED ALLY_DIED for living {other} at the same time_s")
        for (src, other), times in ally_posts.items():
            if src == npc and role.get(other) != rl and any(abs(pt - t) <= tol for pt in times):
                errors.append(f"line {i}: ALLY_DIED from {npc} ({rl}) posted to {other} ({role.get(other)}), another role")
    counts["notes"].append(f"alarm: {n_alarm} ALARM_RAISED, {n_shout} SHOUT ({n_nosound} with sound=no)")
    if look_ends or looks:
        durs = [x for _, x, _ in look_ends]
        ends = {}
        for _, _, e in look_ends:
            ends[e] = ends.get(e, 0) + 1
        span = f", {min(durs):.3f} to {max(durs):.3f} s" if durs else ""
        counts["notes"].append(f"look-around: {len(look_ends) + len(looks)} Alert > Search{span}; ended "
                               + (", ".join(f"{k} {v}" for k, v in sorted(ends.items())) or "none")
                               + (f"; still searching at end of log: {', '.join(sorted(looks))}" if looks else ""))
    if resight_spots:
        n_rs = sum(1 for _, t, npc in resight_spots
                   if any(sn == npc and abs(st - t) <= tol and sd.get("cue") == "spot" for _, st, sn, sd in shouts))
        counts["notes"].append(f"look-around: {len(resight_spots)} Search > Chase enemy_resighted, {n_rs} with a spot SHOUT")
    if heard_lag:
        counts["notes"].append(f"alarm: ALARM_RAISED to heard ALARM: {len(heard_lag)} receivers, "
                               f"{min(heard_lag):.3f} to {max(heard_lag):.3f} s")


STALE_DELAY = 0.5  # T31: staleness is checked every 0.25 s, plus a margin for slow frames


def commitment_checks(rows, params, breaking, errors, counts):
    """T31 commitment-window checks, on the rows in file order (line = index + 2).
    Only files with at least one EVENT_QUEUED rule=commitment are checked, so logs
    from before T31 still pass. breaking = events that may break a window."""
    if not any(r["record"] == "EVENT_QUEUED"
               and parse_detail(r["detail"] or "").get("rule") == "commitment" for r in rows):
        return
    counts["held_checked"] = 0
    state = {}  # npc_id -> last state
    opened = {}  # npc_id -> time_s it entered Attack
    windows = []  # lengths of finished windows
    held = {}  # (npc_id, event id) -> (event, time_s, line)
    outcome = {"accepted": 0, "expired": 0, "dropped by a reset": 0, "open at the end of the log": 0}
    end = 0.0
    for i, r in enumerate(rows, start=2):
        where = f"line {i}"
        try:
            t = float(r["time_s"])
        except (TypeError, ValueError):
            continue
        end = t
        rec, npc, ev = r["record"], r["npc_id"], r["event"]
        detail = parse_detail(r["detail"] or "")
        key = (npc, detail.get("id"))
        if rec in ("STATE_INIT", "STATE_CHANGE") and npc:
            if npc in opened:
                windows.append(t - opened.pop(npc))
            if r["to_state"] == "Attack":
                opened[npc] = t
            state[npc] = r["to_state"]
        elif rec == "EVENT_QUEUED" and detail.get("rule") == "commitment":
            counts["held_checked"] += 1
            if state.get(npc) != "Attack":
                errors.append(f"{where}: {npc} {ev} held with rule=commitment in {state.get(npc)}, not in Attack")
            if ev in breaking:
                errors.append(f"{where}: {npc} {ev} held with rule=commitment, but it may break a window "
                              f"(CanBreakCommitment)")
            held[key] = (ev, t, i)
        elif rec == "EVENT_ACCEPTED":
            if state.get(npc) == "Attack" and ev not in breaking:
                errors.append(f"{where}: {npc} accepted {ev} while in Attack (commitment window, T31)")
            if held.pop(key, None):
                outcome["accepted"] += 1
        elif rec == "EVENT_EXPIRED":
            if held.pop(key, None):
                outcome["expired"] += 1
        elif rec == "EVENT_CLEARED" and "reset" in detail:
            for k in [k for k in held if k[0] == npc]:
                del held[k]
                outcome["dropped by a reset"] += 1
    for (npc, eid), (ev, t, line) in held.items():
        stale = param(params, npc, "T_stale")
        if stale is None:
            errors.append(f"line {line}: {npc} {ev} (id {eid}) held, but no T_stale in its PARAMS row")
        elif end - t > stale + STALE_DELAY:
            errors.append(f"line {line}: {npc} {ev} (id {eid}) held by a window and never accepted, expired "
                          f"or reset, {end - t:.3f} s before the end of the log")
        else:
            outcome["open at the end of the log"] += 1
    counts["notes"].append(f"commitment: {counts['held_checked']} held events: "
                           + ", ".join(f"{v} {k}" for k, v in outcome.items()))
    if windows:
        counts["notes"].append(f"commitment: {len(windows)} finished windows, {min(windows):.3f} to "
                               f"{max(windows):.3f} s, median {statistics.median(windows):.3f} s")


ROUTINE = 6  # T32: priority of a state entered without an active event


def dwell_checks(rows, params, breaking, errors, counts, tol, force=False):
    """T32 minimum dwell time checks, on the rows in file order (line = index + 2).
    Judged only in files with at least one EVENT_QUEUED rule=dwell or with --dwell, so
    logs from before T32 still pass. Reversals within T_dwell are always reported."""
    judge = force or any(r["record"] == "EVENT_QUEUED"
                         and parse_detail(r["detail"] or "").get("rule") == "dwell" for r in rows)
    entered = {}  # npc_id -> (time_s, priority, from_state, to_state) of its last STATE_CHANGE
    held = {}  # (npc_id, event id) -> (event, time_s, line)
    outcome = {"accepted": 0, "expired": 0, "dropped by a reset": 0, "open at the end of the log": 0}
    n_held, early, reversals, end = 0, 0, {}, 0.0
    found = []

    def waits(npc, ev, prio, t):
        """True if the event has to wait for the dwell time of the NPC's state at time t."""
        last, t_dwell = entered.get(npc), param(params, npc, "T_dwell")
        return (last is not None and t_dwell is not None and last[3] not in ("Attack", "Dead")
                and ev not in breaking and prio >= last[1] and t - last[0] < t_dwell - tol)

    for i, r in enumerate(rows, start=2):
        where = f"line {i}"
        try:
            t = float(r["time_s"])
            prio = int(r["priority"]) if r["priority"] else ROUTINE
        except (TypeError, ValueError):
            continue
        end = t
        rec, npc, ev = r["record"], r["npc_id"], r["event"]
        detail = parse_detail(r["detail"] or "")
        key = (npc, detail.get("id"))
        last = entered.get(npc)
        if rec == "STATE_CHANGE" and npc:
            t_dwell = param(params, npc, "T_dwell")
            if t_dwell is None:
                found.append(f"{where}: {npc} STATE_CHANGE, but no T_dwell in its PARAMS row")
            elif last is not None and t - last[0] < t_dwell - tol:
                frm, to = r["from_state"], r["to_state"]
                if to == last[2]:
                    k = f"{to} > {frm} > {to}"
                    reversals[k] = reversals.get(k, 0) + 1
                # T35: TARGET_INVALID held by the commitment window and accepted as the attack ends
                at_attack_end = ev == "TARGET_INVALID" and last[2] == "Attack" and abs(t - last[0]) <= tol
                if frm != "Attack" and to != "Dead" and not at_attack_end:
                    if prio < last[1]:
                        early += 1
                    else:
                        found.append(f"{where}: {npc} {frm} > {to} {t - last[0]:.3f} s after entering {frm}, "
                                     f"less than T_dwell {t_dwell}, and {ev or 'no event'} (priority {prio}) is "
                                     f"not above the state's priority {last[1]}")
            entered[npc] = (t, prio, r["from_state"], r["to_state"])
        elif rec == "EVENT_QUEUED" and detail.get("rule") == "dwell":
            n_held += 1
            if not waits(npc, ev, prio, t):
                found.append(f"{where}: {npc} {ev} held with rule=dwell, but it did not have to wait")
            held[key] = (ev, t, i)
        elif rec == "EVENT_ACCEPTED":
            if waits(npc, ev, prio, t) and not (last[2] == "Attack" and abs(t - last[0]) <= tol):
                found.append(f"{where}: {npc} accepted {ev} (priority {prio}) {t - last[0]:.3f} s after entering "
                             f"{last[3]} (priority {last[1]}), inside T_dwell")
            if held.pop(key, None):
                outcome["accepted"] += 1
        elif rec == "EVENT_EXPIRED":
            if held.pop(key, None):
                outcome["expired"] += 1
        elif rec == "EVENT_CLEARED" and "reset" in detail:
            for k in [k for k in held if k[0] == npc]:
                del held[k]
                outcome["dropped by a reset"] += 1
    counts["notes"].append(f"dwell: {sum(reversals.values())} state reversals within T_dwell"
                           + "".join(f"; {v} x {k}" for k, v in sorted(reversals.items())))
    if not judge:
        counts["notes"].append("dwell: rules not checked (no rule=dwell in this file; --dwell checks anyway)")
        return
    for (npc, eid), (ev, t, line) in held.items():
        stale = param(params, npc, "T_stale")
        if stale is None:
            found.append(f"line {line}: {npc} {ev} (id {eid}) held, but no T_stale in its PARAMS row")
        elif end - t > stale + STALE_DELAY:
            found.append(f"line {line}: {npc} {ev} (id {eid}) held by the dwell time and never accepted, "
                         f"expired or reset, {end - t:.3f} s before the end of the log")
        else:
            outcome["open at the end of the log"] += 1
    errors.extend(found)
    counts["notes"].append(f"dwell: {n_held} held events: " + ", ".join(f"{v} {k}" for k, v in outcome.items())
                           + f"; {early} state changes inside T_dwell by a higher priority")


def recovery_checks(rows, params, errors, counts, tol):
    """T33 recovery-protocol checks, on the rows in file order (line = index + 2).
    Only files with at least one RECOVERY_START are checked."""
    if not any(r["record"] == "RECOVERY_START" for r in rows):
        return
    state = {}  # npc_id -> last state
    holds = set()  # npc_ids that hold a token
    due = {}  # npc_id -> accepted HIT/STAGGERED that needs a RECOVERY_START
    left = {}  # npc_id -> (time_s, line) of an attack_interrupted without RECOVERY_START yet
    died_start = {}  # npc_id -> time_s of its RECOVERY_START DIED
    open_rec = {}  # npc_id -> {"first", "last", "line"} of its running recovery
    actions, times, in_attack = {}, [], []
    restarts, dead_in_attack, unfinished = 0, 0, 0
    end = 0.0
    for i, r in enumerate(rows, start=2):
        where = f"line {i}"
        try:
            t = float(r["time_s"])
        except (TypeError, ValueError):
            continue
        end = t
        rec, npc, ev, tgt = r["record"], r["npc_id"], r["event"], r["target_id"]
        detail = parse_detail(r["detail"] or "")
        for n in [n for n, d in due.items() if t - d["t"] > tol]:
            errors.append(f"line {due[n]['line']}: {n} accepted {due[n]['event']} without RECOVERY_START "
                          f"at the same time_s")
            del due[n]
        for n in [n for n, (lt, _) in left.items() if t - lt > tol]:
            errors.append(f"line {left[n][1]}: {n} attack_interrupted without RECOVERY_START at the same time_s")
            del left[n]
        if rec == "EVENT_ACCEPTED" and ev in ("HIT", "STAGGERED") and npc in state:
            if ev == "STAGGERED" or state[npc] != "Attack":
                due[npc] = {"t": t, "line": i, "event": ev, "state": state[npc], "released": False}
        elif rec == "TOKEN_GRANTED":
            holds.add(npc)
            if npc in open_rec:
                errors.append(f"{where}: {npc} got a token during its recovery (line {open_rec[npc]['line']})")
        elif rec in ("TOKEN_RELEASED", "TOKEN_EXPIRED"):
            holds.discard(npc)
            if npc in due and detail.get("reason") == "attack_interrupted":
                due[npc]["released"] = True
        elif rec in ("STATE_INIT", "STATE_CHANGE") and npc:
            if rec == "STATE_CHANGE" and detail.get("reason") == "attack_interrupted":
                left[npc] = (t, i)
            if rec == "STATE_CHANGE" and r["to_state"] == "Dead":
                open_rec.pop(npc, None)
                if npc not in died_start or abs(t - died_start[npc]) > tol:
                    errors.append(f"{where}: {npc} > Dead without RECOVERY_START DIED at the same time_s")
            state[npc] = r["to_state"]
        elif rec == "DAMAGE" and tgt in open_rec:
            errors.append(f"{where}: {tgt} dealt damage to {npc} during its recovery (line {open_rec[tgt]['line']})")
        elif rec == "RECOVERY_START":
            action = detail.get("action")
            if ev == "DIED":
                died_start[npc] = t
                due.pop(npc, None)
                if action != state.get(npc):
                    errors.append(f"{where}: {npc} action={action}, but its state was {state.get(npc)}")
                dead_in_attack += action == "Attack"
                continue
            d = due.pop(npc, None)
            if d is None or d["event"] != ev:
                errors.append(f"{where}: {npc} RECOVERY_START {ev} without an accepted {ev} at the same time_s "
                              f"that may start it")
            else:
                if action != d["state"]:
                    errors.append(f"{where}: {npc} action={action}, but its state was {d['state']}")
                if d["state"] == "Attack":
                    if npc not in left:
                        errors.append(f"{where}: {npc} recovery from Attack without Attack > WaitCircle "
                                      f"attack_interrupted before it")
                    if detail.get("token") == "yes" and not d["released"]:
                        errors.append(f"{where}: {npc} recovery from Attack without TOKEN_RELEASED attack_interrupted")
            left.pop(npc, None)
            if npc in holds:
                errors.append(f"{where}: {npc} still holds a token after its RECOVERY_START")
            actions[action] = actions.get(action, 0) + 1
            if (detail.get("again") == "yes") != (npc in open_rec):
                errors.append(f"{where}: {npc} again={detail.get('again')}, but a recovery was "
                              f"{'' if npc in open_rec else 'not '}running")
            if npc in open_rec:
                restarts += 1
                open_rec[npc]["last"] = t
            else:
                open_rec[npc] = {"first": t, "last": t, "line": i, "attack": action == "Attack"}
        elif rec == "RECOVERY_END":
            o = open_rec.pop(npc, None)
            if o is None:
                errors.append(f"{where}: {npc} RECOVERY_END without a running recovery")
                continue
            took, stagger = num(detail, "took"), param(params, npc, "StaggerTime")
            if took is None or abs(took - (t - o["first"])) > 0.01:
                errors.append(f"{where}: {npc} took={detail.get('took')}, but the recovery started "
                              f"{t - o['first']:.3f} s before (line {o['line']})")
            if stagger is None:
                errors.append(f"{where}: {npc} RECOVERY_END, but no StaggerTime in its PARAMS row")
            elif t - o["last"] < stagger - tol:
                errors.append(f"{where}: {npc} RECOVERY_END {t - o['last']:.3f} s after the last RECOVERY_START, "
                              f"less than StaggerTime {stagger}")
            if detail.get("state") != state.get(npc):
                errors.append(f"{where}: {npc} RECOVERY_END state={detail.get('state')}, but its state is {state.get(npc)}")
            times.append(t - o["first"])
            if o["attack"]:
                in_attack.append(t - o["first"])
    for n, d in due.items():
        errors.append(f"line {d['line']}: {n} accepted {d['event']} without RECOVERY_START at the same time_s")
    for n, (_, line) in left.items():
        errors.append(f"line {line}: {n} attack_interrupted without RECOVERY_START at the same time_s")
    for n, o in open_rec.items():
        stagger = param(params, n, "StaggerTime")
        if stagger is None or end - o["last"] > stagger + STALE_DELAY:
            errors.append(f"line {o['line']}: {n} recovery never ended, {end - o['last']:.3f} s before the end of the log")
        else:
            unfinished += 1
    total = sum(actions.values())
    counts["notes"].append(f"recovery: {total} RECOVERY_START after a hit ("
                           + (", ".join(f"{v} from {k}" for k, v in sorted(actions.items())) or "none")
                           + f"), {restarts} of them during a recovery; {dead_in_attack} deaths in Attack; "
                           f"{unfinished} open at the end of the log")
    for label, v in (("all", times), ("from Attack", in_attack)):
        if v:
            counts["notes"].append(f"recovery time {label}: {len(v)} finished, {min(v):.3f} to {max(v):.3f} s, "
                                   f"median {statistics.median(v):.3f} s; no limit set (T40)")


STUCK_STATES = {"Patrol", "HoldPost", "Investigate", "Alert", "Chase", "Search"}
STUCK_TOL = 0.3  # T34: the watchdog ticks every 0.25 s, plus a margin for slow frames
STUCK_TOOK_TOL = 0.05  # took= is written from the game clock, time_s from the log clock
STUCK_STATE_ACTIONS = {"search", "home", "chase"}  # stage 3 actions that always change the state (chase: T34b)


def stuck_checks(rows, params, errors, warnings, counts, tol):
    """T34 stuck-watchdog checks, on the rows in file order (line = index + 2).
    Only files with at least one STUCK or STUCK_END row are checked."""
    if not any(r["record"] in ("STUCK", "STUCK_END") for r in rows):
        return
    state = {}  # npc_id -> last state
    dead = set()
    incident = {}  # npc_id -> {"first", "line", "stage"} of its open incident
    last_stuck = {}  # npc_id -> time_s of its last STUCK row
    want_end = {}  # npc_id -> (time_s, line) of a stage 3 row waiting for STUCK_END fallback
    want_change = {}  # npc_id -> (time_s, line) of a stage 3 row waiting for STATE_CHANGE stuck_fallback
    stage3_at = {}  # npc_id -> time_s of its last stage 3 row
    last_change = {}  # npc_id -> (time_s, to_state) of its last STATE_CHANGE
    approach_fails = {}  # npc_id -> approach_failed in a row (T34b)
    ends, stages, took_list = {}, {}, []
    for i, r in enumerate(rows, start=2):
        where = f"line {i}"
        try:
            t = float(r["time_s"])
        except (TypeError, ValueError):
            continue
        rec, npc = r["record"], r["npc_id"]
        detail = parse_detail(r["detail"] or "")
        for waits, what in ((want_end, "STUCK_END reason=fallback"),
                            (want_change, "STATE_CHANGE reason=stuck_fallback")):
            for n in [n for n, (wt, _) in waits.items() if t - wt > tol]:
                errors.append(f"line {waits[n][1]}: {n} stage 3 without {what} at the same time_s")
                del waits[n]
        if rec == "STATE_INIT" and npc:
            state[npc] = r["to_state"]
        elif rec == "STATE_CHANGE" and npc:
            state[npc] = r["to_state"]
            last_change[npc] = (t, r["to_state"])
            if r["to_state"] == "Dead":
                dead.add(npc)
            reason = detail.get("reason", "")
            if reason == "approach_failed" and r["to_state"] == "WaitCircle":
                approach_fails[npc] = approach_fails.get(npc, 0) + 1
            elif reason.startswith("attack_") or r["to_state"] not in ("Attack", "WaitCircle"):
                approach_fails[npc] = 0
            if detail.get("reason") == "stuck_fallback":
                if npc in want_change:
                    del want_change[npc]
                elif abs(t - stage3_at.get(npc, -1e9)) > tol:
                    errors.append(f"{where}: {npc} STATE_CHANGE reason=stuck_fallback without a stage 3 "
                                  f"STUCK at the same time_s")
        elif rec == "STUCK":
            stage = detail.get("stage", "")
            action = detail.get("action", "")
            after = detail.get("after")
            stages[(stage, action)] = stages.get((stage, action), 0) + 1
            if npc in dead:
                errors.append(f"{where}: {npc} STUCK after it died")
            st = state.get(npc)
            src = detail.get("src")
            o = incident.get(npc)
            approach = src == "approach_failed" or (o is not None and o.get("approach"))
            if src is not None and src != "approach_failed":
                errors.append(f"{where}: {npc} STUCK src={src} (expected approach_failed)")
            if approach:
                if st != "WaitCircle":
                    errors.append(f"{where}: {npc} STUCK src=approach_failed in state {st} (expected WaitCircle)")
                if o is None and approach_fails.get(npc, 0) < 2:
                    errors.append(f"{where}: {npc} STUCK src=approach_failed after "
                                  f"{approach_fails.get(npc, 0)} approach_failed in a row (expected at least 2)")
                if o is None:
                    approach_fails[npc] = 0
            elif st not in STUCK_STATES:
                errors.append(f"{where}: {npc} STUCK in state {st}")
            if detail.get("state") != st:
                errors.append(f"{where}: {npc} STUCK state={detail.get('state')}, but its state is {st}")
            t_stuck = param(params, npc, "T_stuck")
            if t_stuck is not None and npc in last_stuck and after is None and not approach \
                    and t - last_stuck[npc] < t_stuck - STUCK_TOL:
                errors.append(f"{where}: {npc} STUCK {t - last_stuck[npc]:.3f} s after its previous STUCK, "
                              f"less than T_stuck {t_stuck}")
            last_stuck[npc] = t
            if action == "none":
                if stage != "1":
                    errors.append(f"{where}: {npc} STUCK action=none with stage={stage} (expected 1)")
            else:
                prev = o["stage"] if o else "0"
                expected = {"1": ("0",), "2": ("1",), "3": ("1",) if after == "alt_none" else ("2",)}
                if approach:  # T34b: the walk-in watch starts at the detour
                    expected = {"2": ("0",), "3": ("0",) if after == "alt_none" else ("2",)}
                if stage not in expected:
                    errors.append(f"{where}: {npc} STUCK stage={stage!r} is not 1, 2 or 3")
                elif prev not in expected[stage]:
                    errors.append(f"{where}: {npc} STUCK stage {stage} after stage {prev} of the same incident"
                                  + (f" (after={after})" if after else ""))
            if o is None:
                o = incident[npc] = {"first": t, "line": i, "stage": "0", "approach": src == "approach_failed"}
            o["stage"] = stage
            if stage == "3":
                stage3_at[npc] = t
                want_end[npc] = (t, i)
                if action in STUCK_STATE_ACTIONS or (action == "post_here" and st == "Alert"):
                    want_change[npc] = (t, i)
        elif rec == "STUCK_END":
            reason = detail.get("reason", "")
            ends[reason] = ends.get(reason, 0) + 1
            o = incident.pop(npc, None)
            if o is None:
                errors.append(f"{where}: {npc} STUCK_END reason={reason} without an open incident")
            else:
                took = num(detail, "took")
                if took is None or abs(took - (t - o["first"])) > STUCK_TOOK_TOL:
                    errors.append(f"{where}: {npc} took={detail.get('took')}, but the incident started "
                                  f"{t - o['first']:.3f} s earlier (line {o['line']})")
                took_list.append(t - o["first"])
            if reason == "fallback":
                if npc in want_end:
                    del want_end[npc]
                else:
                    errors.append(f"{where}: {npc} STUCK_END reason=fallback without a stage 3 STUCK "
                                  f"at the same time_s")
            elif npc in want_end:
                errors.append(f"line {want_end[npc][1]}: {npc} stage 3 ended with reason={reason}, not fallback")
                del want_end[npc]
            if reason == "state_change":
                lc = last_change.get(npc)
                if lc is None or t - lc[0] > tol or lc[1] != detail.get("to"):
                    errors.append(f"{where}: {npc} STUCK_END state_change to={detail.get('to')} without a "
                                  f"STATE_CHANGE to it at the same time_s")
    for waits, what in ((want_end, "STUCK_END reason=fallback"),
                        (want_change, "STATE_CHANGE reason=stuck_fallback")):
        for n, (_, line) in waits.items():
            errors.append(f"line {line}: {n} stage 3 without {what} at the same time_s")
    for n, o in incident.items():
        warnings.append(f"line {o['line']}: {n} stuck incident still open at the end of the log")
    counts["notes"].append("stuck: incidents by end reason: "
                           + (", ".join(f"{k} {v}" for k, v in sorted(ends.items())) or "none")
                           + f"; {len(incident)} open at the end of the log")
    counts["notes"].append("stuck: STUCK rows by stage/action: "
                           + (", ".join(f"{s}/{a} {v}" for (s, a), v in sorted(stages.items())) or "none"))
    if took_list:
        counts["notes"].append(f"stuck incident time: {len(took_list)} closed, {min(took_list):.3f} to "
                               f"{max(took_list):.3f} s, median {statistics.median(took_list):.3f} s; "
                               f"no limit set (T40)")


FIGHT_STATES = {"Chase", "WaitCircle", "Attack"}
TGT_WHY = {"dead", "gone", "not_enemy", "unreachable"}
TGT_OPEN_ACTIONS = {"posted", "none"}
TGT_END_ACTIONS = {"retarget", "search", "kept", "cleared"}
TGT_DETECT = 0.25 + 0.3  # T35: the watchdog ticks every 0.25 s, plus a margin for slow frames
SIGHT_TICK = 0.1  # MeleeCheck runs every 0.1 s
SIGHT_RETURN = 1.5  # report only: back in the fight this soon after sight_blocked


def sight_checks(rows, params, errors, counts, tol):
    """Sight before attack (23 Dec 2026), on the rows in file order (line = index + 2).
    Only NPCs with sight_rule=1 in PARAMS are checked, so older logs do not change."""
    ruled = {n for n, d in params.items() if d.get("sight_rule") == "1"}
    if not ruled:
        return
    sees = {}  # (npc, target) -> True, False, or None (unknown after ignored_invalid)
    lost_at = {}  # (npc, target) -> time_s of its last SIGHT_LOST
    state, target = {}, {}  # npc -> state / target= of its last state row or RETARGET
    wc_since, blocked_at, blind_since = {}, {}, {}
    blocked, returns, longest = 0, 0, None

    def end_blind(npc, t, line):
        nonlocal longest
        start = blind_since.pop(npc, None)
        if start is not None and (longest is None or t - start > longest[0]):
            longest = (t - start, npc, line)

    for i, r in enumerate(rows, start=2):
        npc, rec, tgt = r["npc_id"], r["record"], r["target_id"]
        if npc not in ruled:
            continue
        try:
            t = float(r["time_s"])
        except (TypeError, ValueError):
            continue
        where, detail = f"line {i}", parse_detail(r["detail"] or "")
        if rec == "PERCEPTION" and "SIGHT_GAINED" in detail:
            sees[npc, tgt] = True
        elif rec == "PERCEPTION" and "SIGHT_LOST" in detail:
            sees[npc, tgt] = False
            lost_at[npc, tgt] = t
        elif rec == "NOTE" and "ignored_invalid" in detail:
            sees[npc, tgt] = None
        elif rec == "RETARGET" and detail.get("action") == "retarget":
            target[npc] = tgt
        elif rec == "EVENT_ACCEPTED" and r["event"] == "ENEMY_SEEN" and tgt:
            target[npc] = tgt  # a new target during a chase has no state row
        elif rec in ("TOKEN_GRANTED", "TOKEN_DENIED") and sees.get((npc, tgt), False) is False:
            errors.append(f"{where}: {rec} for {npc}, which does not see {tgt}")
        elif rec in ("STATE_INIT", "STATE_CHANGE"):
            frm, to, reason = r["from_state"], r["to_state"], detail.get("reason", "")
            if "target" in detail:
                target[npc] = detail["target"]
            elif reason.startswith("attacked") and "by" in detail:
                target[npc] = detail["by"]
            who = target.get(npc)
            blind = sees.get((npc, who), False) is False
            if (frm, to) in (("Chase", "Attack"), ("Chase", "WaitCircle"), ("WaitCircle", "Attack")) and blind:
                errors.append(f"{where}: {npc} {frm} > {to}, but it does not see its target {who}")
            if reason == "sight_blocked":
                blocked += 1
                blocked_at[npc] = t
                dwell, lost = param(params, npc, "T_dwell"), lost_at.get((npc, who))
                since = max(wc_since.get(npc, 0.0), lost if lost is not None else 0.0)
                if (frm, to) != ("WaitCircle", "Chase"):
                    errors.append(f"{where}: {npc} {frm} > {to} with reason sight_blocked")
                elif sees.get((npc, who), False):
                    errors.append(f"{where}: {npc} WaitCircle > Chase sight_blocked, but it sees {who}")
                elif dwell is None:
                    errors.append(f"{where}: {npc} sight_blocked, but no T_dwell in its PARAMS row")
                elif t - since < dwell - SIGHT_TICK - tol:
                    errors.append(f"{where}: {npc} sight_blocked {t - since:.3f} s after it lost sight or "
                                  f"entered WaitCircle, less than T_dwell {dwell}")
            elif to in ("WaitCircle", "Attack") and npc in blocked_at:
                returns += t - blocked_at.pop(npc) < SIGHT_RETURN
            if to == "WaitCircle":
                wc_since[npc] = t
            state[npc] = to
        blind = state.get(npc) == "Chase" and sees.get((npc, target.get(npc)), False) is False
        if not blind:
            end_blind(npc, t, i)
        elif npc not in blind_since:
            blind_since[npc] = t
    for npc in list(blind_since):
        end_blind(npc, float(rows[-1]["time_s"]), len(rows) + 1)
    counts["notes"].append(f"sight: {blocked} WaitCircle > Chase sight_blocked, {returns} back in the fight "
                           f"within {SIGHT_RETURN:g} s"
                           + (f"; longest Chase without sight {longest[0]:.3f} s ({longest[1]}, until line "
                              f"{longest[2]})" if longest else ""))


TGT_TOOK_TOL = 0.05  # took= is written from the game clock, time_s from the log clock


def target_checks(rows, flags, version, errors, warnings, counts, tol):
    """T35 target-watchdog checks, on the rows in file order (line = index + 2).
    Only files with at least one INVALID_TARGET or RETARGET row, or with T_unreach
    in a PARAMS row (the T35 build), are checked, so older logs still pass. With tgtwd=off the behaviour
    rules go to INFO lines "<version>: (layer off: target) ..."; the format rules
    and 'action=none iff tgtwd=off' stay errors."""
    has_rows = any(r["record"] in ("INVALID_TARGET", "RETARGET")
                   or (r["record"] == "NOTE" and "ignored_invalid" in (r["detail"] or "")) for r in rows)
    ignored = {}  # why -> NOTE ignored_invalid rows (report only)
    t35_build = any(r["record"] == "PARAMS" and "T_unreach=" in (r["detail"] or "") for r in rows)
    if not (has_rows or t35_build):
        return  # a log from before the T35 build
    on = True if flags is None else flags["tgtwd"]
    gated = []
    beh = errors if on else gated  # behaviour rules of the layer
    beh_w = warnings if on else gated
    state, target, target_line = {}, {}, {}  # npc -> state; npc -> current target id (target= / RETARGET)
    died = {}  # actor id -> time_s of its DEATH
    open_inc = {}  # npc -> dict(start, why, old, line, kept_from)
    posted_inv = set()  # (npc, round(time_s, 3)) of EVENT_POSTED TARGET_INVALID
    retarget_sc = {}  # (npc, round(t, 3)) -> line of STATE_CHANGE reason=retarget
    search_sc = set()  # (npc, round(t, 3)) of STATE_CHANGE > Search/Chase reason=target_invalid
    want_detect = []  # (npc, dead id, death time, line) waiting for INVALID_TARGET why=dead
    by_why, by_action, took_list, kept_list = {}, {}, [], []
    off_open = {}  # tgtwd=off: npc -> (start, line) of an INVALID_TARGET, closed when it leaves the fight
    for r in rows:
        if r["record"] == "EVENT_POSTED" and r["event"] == "TARGET_INVALID" and r["npc_id"]:
            try:
                posted_inv.add((r["npc_id"], round(float(r["time_s"]), 3)))
            except ValueError:
                pass
    end_t = None
    for i, r in enumerate(rows, start=2):
        where = f"line {i}"
        try:
            t = float(r["time_s"])
        except (TypeError, ValueError):
            continue
        end_t = t
        rec, npc, tgt = r["record"], r["npc_id"], r["target_id"]
        d = parse_detail(r["detail"] or "")
        key = (npc, round(t, 3))
        # detection windows that have run out
        for w in list(want_detect):
            n, dead, td, line = w
            if t > td + TGT_DETECT:
                want_detect.remove(w)
                if state.get(n) in FIGHT_STATES and target.get(n) == dead and n not in died:
                    beh.append(f"line {line}: {n} kept dead target {dead} in {state[n]} for "
                               f"{TGT_DETECT:g} s after its DEATH without INVALID_TARGET why=dead")
        if rec == "DEATH" and npc:
            died[npc] = t
            for n, st in state.items():
                if st in FIGHT_STATES and target.get(n) == npc and n != npc:
                    want_detect.append((n, npc, t, i))
            if npc in off_open:
                s0, _ = off_open.pop(npc)
                kept_list.append(t - s0)
            continue
        if rec in ("STATE_INIT", "STATE_CHANGE") and npc:
            frm, to = r["from_state"], r["to_state"]
            reason = d.get("reason", "")
            if to in FIGHT_STATES:
                if "target" in d:
                    target[npc] = d["target"]
                    target_line[npc] = i
                    dead_t = died.get(d["target"])
                    if rec == "STATE_CHANGE" and on and dead_t is not None and t > dead_t + TGT_DETECT:
                        beh.append(f"{where}: {npc} {frm} > {to} with target={d['target']}, which died "
                                   f"at time_s {dead_t}")
            else:
                target.pop(npc, None)
                if npc in off_open:
                    s0, _ = off_open.pop(npc)
                    kept_list.append(t - s0)
            if rec == "STATE_CHANGE" and reason == "retarget":
                retarget_sc[key] = i
                if not (frm == "WaitCircle" and to == "Chase"):
                    beh.append(f"{where}: {npc} STATE_CHANGE reason=retarget is {frm} > {to} "
                               f"(expected WaitCircle > Chase)")
            if rec == "STATE_CHANGE" and reason == "target_invalid":
                search_sc.add(key)
                if to not in ("Search", "Chase"):
                    beh.append(f"{where}: {npc} STATE_CHANGE reason=target_invalid to {to} "
                               f"(expected Search, or Chase as fallback)")
            state[npc] = to
            continue
        if rec == "EVENT_POSTED" and r["event"] == "ENEMY_SEEN" and on and tgt in died and t > died[tgt] + tol:
            errors.append(f"{where}: {npc} EVENT_POSTED ENEMY_SEEN with source {tgt}, which died at "
                          f"time_s {died[tgt]} (tgtwd=on ignores dead targets)")
            continue
        if rec == "NOTE" and "ignored_invalid" in d:
            ignored[d.get("why")] = ignored.get(d.get("why"), 0) + 1
            if not on:
                errors.append(f"{where}: {npc} NOTE ignored_invalid with tgtwd=off (the watchdog ignores "
                              f"no sighting when off)")
            continue
        if rec == "INVALID_TARGET":
            why, action = d.get("why"), d.get("action")
            if why not in TGT_WHY:
                errors.append(f"{where}: INVALID_TARGET why={why!r} is not one of {sorted(TGT_WHY)}")
            if action not in TGT_OPEN_ACTIONS:
                errors.append(f"{where}: INVALID_TARGET action={action!r} is not posted or none")
            elif (action == "none") == on:
                errors.append(f"{where}: INVALID_TARGET action={action} with tgtwd={'on' if on else 'off'} "
                              f"(action=none exactly when the watchdog is off)")
            if state.get(npc) not in FIGHT_STATES:
                errors.append(f"{where}: {npc} INVALID_TARGET in state {state.get(npc)} (only in Chase, "
                              f"WaitCircle or Attack)")
            if d.get("state") != state.get(npc):
                errors.append(f"{where}: {npc} INVALID_TARGET state={d.get('state')}, but its state is "
                              f"{state.get(npc)}")
            if why == "dead" and tgt and tgt not in died:
                errors.append(f"{where}: {npc} INVALID_TARGET why=dead, but {tgt} has no DEATH before it")
            if why == "unreachable" and num(d, "for") is None:
                errors.append(f"{where}: {npc} INVALID_TARGET why=unreachable without numeric for=")
            if action == "posted" and key not in posted_inv:
                errors.append(f"{where}: {npc} INVALID_TARGET action=posted without EVENT_POSTED "
                              f"TARGET_INVALID at the same time_s")
            by_why[why] = by_why.get(why, 0) + 1
            want_detect[:] = [w for w in want_detect if not (w[0] == npc and w[1] == tgt)]
            if on:
                if npc in open_inc:
                    errors.append(f"{where}: {npc} INVALID_TARGET while its incident from line "
                                  f"{open_inc[npc]['line']} is still open")
                open_inc[npc] = {"start": t, "why": why, "old": tgt, "line": i}
            else:
                off_open.setdefault(npc, (t, i))
            continue
        if rec == "RETARGET":
            action = d.get("action")
            by_action[action] = by_action.get(action, 0) + 1
            if not on:
                errors.append(f"{where}: {npc} RETARGET with tgtwd=off (the watchdog only logs "
                              f"INVALID_TARGET action=none when off)")
                continue
            if action not in TGT_END_ACTIONS:
                errors.append(f"{where}: RETARGET action={action!r} is not one of {sorted(TGT_END_ACTIONS)}")
            o = open_inc.pop(npc, None)
            if o is None:
                errors.append(f"{where}: {npc} RETARGET action={action} without an open INVALID_TARGET")
                continue
            if d.get("why") != o["why"] or d.get("from") != o["old"]:
                errors.append(f"{where}: {npc} RETARGET why={d.get('why')};from={d.get('from')}, its "
                              f"INVALID_TARGET (line {o['line']}) has why={o['why']};target {o['old']}")
            took = num(d, "took")
            if took is None or abs(took - (t - o["start"])) > TGT_TOOK_TOL:
                errors.append(f"{where}: {npc} RETARGET took={d.get('took')}, but the incident opened "
                              f"{t - o['start']:.3f} s before (line {o['line']})")
            else:
                took_list.append((took, npc, action, i))
            if action == "retarget":
                if not tgt or tgt == o["old"]:
                    errors.append(f"{where}: {npc} RETARGET action=retarget to {tgt!r}, not a new target")
                elif tgt in died:
                    errors.append(f"{where}: {npc} RETARGET action=retarget to {tgt}, which died at "
                                  f"time_s {died[tgt]}")
                if key in retarget_sc:
                    retarget_sc.pop(key)
                elif state.get(npc) == "WaitCircle":
                    errors.append(f"{where}: {npc} retargeted in WaitCircle without STATE_CHANGE "
                                  f"WaitCircle > Chase reason=retarget at the same time_s")
                target[npc] = tgt
            elif action == "search":
                if key not in search_sc:
                    errors.append(f"{where}: {npc} RETARGET action=search without STATE_CHANGE > Search "
                                  f"(or > Chase) reason=target_invalid at the same time_s")
                search_sc.discard(key)
            continue
    for (n, tk), line in retarget_sc.items():
        errors.append(f"line {line}: {n} STATE_CHANGE reason=retarget without RETARGET action=retarget "
                      f"at the same time_s")
    for n, tk in search_sc:
        if on:
            errors.append(f"time_s {tk}: {n} STATE_CHANGE reason=target_invalid without RETARGET "
                          f"action=search at the same time_s")
    for n, o in open_inc.items():
        warnings.append(f"line {o['line']}: {n} target incident why={o['why']} still open at the end of the log")
    for n, (s0, line) in off_open.items():
        if end_t is not None:
            kept_list.append(end_t - s0)
    counts["notes"].append("target: incidents by why: "
                           + (", ".join(f"{k} {v}" for k, v in sorted(by_why.items(), key=str)) or "none")
                           + "; endings by action: "
                           + (", ".join(f"{k} {v}" for k, v in sorted(by_action.items(), key=str)) or "none"))
    if ignored:
        counts["notes"].append("target: sightings ignored (NOTE ignored_invalid) by why: "
                               + ", ".join(f"{k} {v}" for k, v in sorted(ignored.items(), key=str)))
    if took_list:
        lt = max(took_list)
        counts["notes"].append(f"target: longest incident took={lt[0]:.3f} s ({lt[1]}, {lt[2]}, line {lt[3]}); "
                               f"no limit set (T40)")
    if not on and kept_list:
        gated.append(f"kept_s (invalid target kept until the NPC left the fight or the log ended): "
                     f"{len(kept_list)} incidents, {min(kept_list):.3f} to {max(kept_list):.3f} s, "
                     f"median {statistics.median(kept_list):.3f} s")
    for x in gated:
        counts["notes"].append(f"{(version or '').lower()}: (layer off: target) {x}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("logs", nargs="+")
    p.add_argument("--tables", default=os.path.join("docs", "design", "Tables"))
    p.add_argument("--report", help="write the report to this NEW file")
    p.add_argument("--tol", type=float, default=0.001,
                   help="seconds a timed row may come early (T20 checks); default 0.001")
    p.add_argument("--dwell", action="store_true",
                   help="apply the T32 dwell rules even if no event was held (logs of the T32 build)")
    a = p.parse_args()
    prio = os.path.join(a.tables, "DT_EventPriority.csv")
    events = table_names(prio, ["---"])
    breaking = breaking_events(prio)
    trans = os.path.join(a.tables, "DT_AllowedTransitions.csv")
    states = table_names(trans, ["From", "To"])
    allowed = table_pairs(trans)
    vtable = version_table(os.path.join(a.tables, "DT_AIVersions.csv"))
    lines, failed = [], 0
    for path in a.logs:
        errors, warnings, n, counts = check(path, events, states, allowed, breaking, a.tol, a.dwell, vtable)
        status = "OK" if not errors else "ERRORS"
        failed += bool(errors)
        lines.append(f"{path}: {status}, {n} rows, {counts['STATE_INIT']} STATE_INIT, "
                     f"{counts['STATE_CHANGE']} STATE_CHANGE, {counts['ILLEGAL_TRANSITION']} ILLEGAL_TRANSITION, "
                     f"{counts['lose_checked']} T_lose checks, {counts['search_checked']} T_search checks, "
                     f"{counts['DAMAGE']} DAMAGE, {counts['DEATH']} DEATH, "
                     f"{counts['attack_checked']} Attack checks, {counts['cooldown_checked']} cooldown checks, "
                     f"{counts['token_rows']} TOKEN rows"
                     + (f", {counts['circle_checked']} circle checks" if "circle_checked" in counts else "")
                     + (f", {counts['held_checked']} held events" if "held_checked" in counts else ""))
        lines += [f"  ERROR {e}" for e in errors[:50]]
        lines += [f"  WARNING {w}" for w in warnings]
        lines += [f"  INFO {x}" for x in counts["notes"]]
    text = "\n".join(lines)
    print(text)
    if a.report:
        if os.path.exists(a.report):
            sys.exit(f"{a.report} exists; not overwriting it")
        with open(a.report, "x", encoding="utf-8") as f:
            f.write(text + "\n")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
