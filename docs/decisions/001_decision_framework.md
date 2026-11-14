# 001 Decision framework: Behavior Tree vs StateTree

Status: Behavior Tree half written from the T06 build (14 Nov 2026). StateTree half (T07) and the final decision (T08) are not done yet.
Engine: Unreal Engine 5.8, Blueprint only.
Author: Bekhan Rashidbekov. AI assistance (Claude) is recorded in the AI-assistance log.

## 1. Purpose

Choose ONE framework for the NPC decision logic. Only the decision logic changes between the two versions. Perception, NavMesh navigation, the Blackboard or variables, and combat stay the same. The same small NPC is built twice (T06 Behavior Tree, T07 StateTree) and compared with criteria and weights that were fixed before testing.

## 2. Spike setup (Behavior Tree)

- Level: `Lvl_AI_Spike_BT`, with a NavMesh Bounds Volume and two Target Points (`TP_A`, `TP_B`).
- NPC: `BP_SpikeNPC` (Character), controller `BP_SpikeAIC`, Blackboard `BB_Spike`, tree `BT_Spike`.
- The player character uses the same Animation Blueprint (`ABP_Unarmed`) as the NPC.
- Perception on the AI controller: Sight and Hearing (Hearing range 3000 cm).
- Blackboard keys: `SelfActor`, `TargetActor` (Object), `PatrolTarget` (Object), `InCommitment` (Bool), `WasHit` (Bool), `HeardNoise` (Bool), `NoiseLocation` (Vector).
- Test triggers in the Level Blueprint: left mouse click calls the NPC hit event (stand-in for a real sword hit); key N reports a noise at the player's location with the tag `Noise`.
- Custom Blueprint tasks: `BTT_NextPatrolPoint`, `BTT_FakeSwing`, `BTT_HitReact`, `BTT_ClearNoise`.

## 3. Final tree (priority from left to right)

| Priority | Branch | Condition (Blackboard decorator) | Children |
|---|---|---|---|
| 1 | Hit | `WasHit` is set, aborts both | `BTT_HitReact` (waits 1.0 s, then clears `WasHit`) |
| 2 | Chase | `TargetActor` is set, aborts lower priority | Move To `TargetActor`, then `BTT_FakeSwing` |
| 3 | Noise | `HeardNoise` is set, aborts lower priority | Move To `NoiseLocation`, Wait 1.0 s, `BTT_ClearNoise` |
| 4 | Patrol | none | `BTT_NextPatrolPoint`, Move To `PatrolTarget`, Wait |

`BTT_FakeSwing` sets `InCommitment` to true, waits 1.0 s and sets it to false. It also has an Abort event that sets `InCommitment` to false.

## 4. Scenarios tested (my observations)

- Patrol: the NPC walks between `TP_A` and `TP_B` along the NavMesh path and repeats.
- See player: sight sets `TargetActor`; the NPC chases and then swings. Losing sight clears `TargetActor`.
- Hit during a swing: the hit branch interrupts the swing; the tree returns to chase or patrol afterwards.
- Noise: the NPC walks to the noise location, waits, clears `HeardNoise` and returns to patrol.
- Commitment: after the Abort event was added, `InCommitment` is true only during a swing (confirmed by observation in the Blackboard debugger).

## 5. How each requirement was expressed in the Behavior Tree

- Pre-emption (a hit interrupts everything): a Blackboard decorator with observer aborts on the first branch.
- Commitment window (do not leave the swing): a flag `InCommitment` set by the task, plus branch order. In the first order (Hit, Noise, Chase, Patrol) a noise could cut off a chase. I changed the order to Hit, Chase, Noise, Patrol, so a noise cannot interrupt the chase or the swing.
- Cleanup: a task that is aborted does not clean up by itself. `InCommitment` stayed true after a cut-off swing until I added the Abort event to `BTT_FakeSwing`.
- Remembering the player: when sight is lost the tree has no target. After a hit the NPC forgot the player and went back to patrol. I decided not to add a "last known position" search in this spike (out of scope for T06).

## 6. Problems met and what they showed

- Missing white (exec) wires in task graphs caused two stuck states: the tree stayed inside `BTT_FakeSwing`, and `HeardNoise` stayed true because `BTT_ClearNoise` was missing as the third child of the noise branch. The BT debugger highlight and the Blackboard panel showed both quickly.
- Priority order bug: with Noise above Chase, the NPC saw the player but still went to the noise first. Reordering the branches fixed it.
- Stuck `InCommitment`: see section 5, cleanup.
- Blueprint-editor mistakes, not specific to Behavior Trees: wrong Blackboard node picked several times, Key Name needs a Make Literal Name node, a wrong Animation setup (the NPC stayed in idle until "Use Acceleration for Paths" was enabled in its Character Movement).

## 7. Time spent (my own estimate)

- Building the Behavior Tree version: 8 h
- Debugging: 1 h
- Total: 9 h

These are estimates from memory, not logged times. The same kind of estimate will be used for the StateTree version so the two are comparable. The estimate includes learning the Blueprint editor as a beginner.

## 8. Comparison (fill in after T07; leave empty until tested)

Weights are set before testing and are not changed afterwards.

| Criterion | Weight | Behavior Tree | StateTree |
|---|---|---|---|
| Build time | | | |
| Learning difficulty | | | |
| Adding an interrupt | | | |
| Clarity of the logic | | | |
| Debugging | | | |
| Logging decision transitions | | | |
| Performance with about 12 NPCs | | | |
| Fit with perception, arbiter and attack tokens | | | |

Logging of decision transitions and performance with about 12 NPCs were not tested in the Behavior Tree spike. Any measured value must come from my own logs.

## 9. Decision (T08)

Not yet decided.
