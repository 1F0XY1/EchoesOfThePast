# T27b steps 13-15, changes made by Claude on 1 Dec 2026 (not committed)
- NEW Content/Combat/Anims/AM_NPC_HitReact (MM_HitReact_Front_Lgt_01, DefaultSlot, auto blend out on, blend 0.25/0.25, 0.7 s)
- BP_NPCBase, BP_Defender, BP_Ally, BP_TestDummy class defaults: HitReactMontage = AM_NPC_HitReact; same on the 5 NPC instances in Lvl_Core_Test (level saved)
- BP_AIC_Base: Bind Event to OnDamaged (after the OnDeath bind) > custom event OnNPCDamaged(Amount, Instigator) > HandleDamaged
- BP_AIC_Base new functions: HandleDamaged(Amount, Instigator; local HitType), HandleHit(NewEvent), OnStaggerEnd(), HandleAttacked(NewEvent)
- BP_AIC_Base HandleActiveEvent switch: STAGGERED + HIT > HandleHit, ATTACKED > HandleAttacked
- BT_Defender: new leftmost "Staggered" Sequence (Blackboard decorator IsStaggered Is Set, On Value Change, aborts Both) > Wait 0.1
- Small deviation: HandleHit calls PlayHitReact on ControlledNPC directly (it is already a BP_NPCBase reference, so no Cast node)
- Backup: BT_Defender.uasset before the change, and its copy-text, in this folder
- Camera fix (1 Dec 2026, Bekhan asked): BP_NPCBase and BP_ThirdPersonCharacter > StartRagdoll: new Set Collision Response to Channel (Mesh, Camera, Ignore) between SetCollisionProfileName "Ragdoll" and SetSimulatePhysics. Compiled clean, saved.
# Step 16-18 (1 Dec 2026, Claude)
- BP_AIC_Base EventGraph OnNPCDeath: PostAIEvent(DIED, Source Instigator, Location ControlledNPC, "health_zero") > Branch NOT Accepted > PrintString "DIED refused for <id>" > HandleDeath(Instigator)
- BP_AIC_Base new function HandleDied(NewEvent) > HandleDeath(NewEvent.Source); HandleActiveEvent switch DIED pin > HandleDied
- BP_AIC_Base HandleDeath: after StopLogic: ClearAndInvalidateTimerByHandle(StaggerTimer), (MeleeCheckTimer), Set IsStaggered false, Clear Focus, then ResetArbiter
- BP_NPCBase StartRagdoll: Set Collision Response to Channel (Mesh, Pawn, Ignore) after the Camera one. Capsule Pawn Ignore was already in PlayDeath (T24).
- Stimuli source: BP_NPCBase has no AIPerceptionStimuliSource component -> 16c.3 skipped (T35 question)
- tools/scoring/check_ailog.py: Chase > Search after "attacked;" without sight measured from the > Chase row (step 15c); other T27 checks were already there from T27a
- docs/eval/ai_log_format.md, docs/design/ai_spec.md: T20 + T27 notes (step 18). Backups *.bak in this folder.
