# Camera fix, part 2 (1 Dec 2026, Claude)
Cause found with a per-frame camera-probe trace in PIE: the NPC CapsuleComponent (Pawn profile) blocks the Camera channel, so a living or dying NPC near the player pulled the spring arm in from 400 to 104 (hit = BP_Defender_C_2.CollisionCylinder).
Change: CapsuleComponent Camera response = Ignore (profile becomes Custom) on the BP_NPCBase, BP_Defender, BP_Ally, BP_TestDummy class defaults and on the 5 NPCs placed in Lvl_Core_Test. Mesh was already Camera = Ignore. Compiled clean, saved.
Earlier part 1 (StartRagdoll Mesh Camera Ignore) is kept.
Files in this folder are the versions before part 2.
