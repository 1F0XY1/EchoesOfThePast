# Battle Presentation Concept: Ordu-Baliq, 840 (Working Title: Echoes of the Past)

**FYP COMP 4811, AI-Driven NPC Behavior in a Culturally Informed UE5 Game Prototype**

Student: Bekhan Rashidbekov · Status: DRAFT v3, 11 Nov 2026 (aligned with the signed final proposal) · Historical elements pending validation by the Project Owner (Dr. Amrisho Lashkariev). Historical tags follow Historical_Context_840.md v0.4: [E] established, [U] uncertain, [F] fictionalized.

**Changes from v2.1 (to match the final proposal):**
- Riding is a **stretch** feature, not core. The base game has a cutscene charge, then S1 is played on foot. Riding in S1 is built only if the horse system is funded and the AI work is on schedule at the end of February 2027.
- The duel is one phase in the core. The second phase (another weapon), the finishing cutscene and shield parry are stretch.
- The evaluation protocol changes from 5 scenarios x 10 runs x 2 versions to 5 scenarios x 3 versions x 30 seeded runs = 450 paired runs. The "mounted player" scenario is replaced (section 7).
- Paid assets: the proposal now requests a limited number of paid assets (horse system, melee animation bundle). The "proposal conflict" note is removed.
- Visual layers 2 to 4 and fleeing civilians are stretch visuals, built last, with the proposal's cut order.
- Dialogue is English subtitles only; the alarm cues are marked [F].

## 1. Core idea: a guided assault

The game feels large because the player moves through a staged sequence, not because thousands of AI characters are simulated. A small number of fully simulated fighters near the player are surrounded by cheaper visual layers. Total playtime is about 15 minutes; the playable assault is about 10 minutes.

**Core loop in every gameplay sequence (reach-and-clear):**
1. An objective line appears ("Break the line before the gate").
2. The player moves with autonomous allies toward the objective.
3. Defenders detect the attack, raise the alarm and fight.
4. The area is cleared, which triggers an event (gate opens, squads split, duel begins).
5. Checkpoint saved; the next objective appears.

**Failure:** if the player dies, the current sequence restarts from its checkpoint and all NPCs in it are reset (checkpoints that reset NPCs are a proposal requirement, FR9).

**Player:** an unnamed, fictional Kyrgyz warrior **[F]**. No dialogue lines required.
**Allies:** fully autonomous; the player gives no commands.
**Dialogue:** English subtitles only; no voice acting. All text approved by the Project Owner before use.

## 2. Layers of detail

| Layer | What it is | Where | Cost | Status |
| --- | --- | --- | --- | --- |
| 1. Real fighters | Full AI: allies and defenders near the player, about 12 at once (confirmed by profiling) | Within about 20 to 30 m of the player | High; this is what is evaluated | Core |
| 2. Ambient fighters | Non-AI characters looping fight animations | Behind the real fighters, about 30 to 60 m | Low | Stretch, built last |
| 3. Distant mass | Lines of banners, silhouettes, simple animated crowds | Far field | Very low | Stretch, built last |
| 4. Atmosphere | Fire, smoke, drums, horns, crowd noise | Everywhere | Low to medium | Drum and horn alarm is core (AI cue); fire and smoke detail is stretch |

Only Layer 1 has real AI, and the evaluation measures Layer 1 only. If shown, fleeing civilians in S3 are simple flee agents with their own small budget (a stretch visual, first to move to cutscenes only); they are not part of the evaluation. Layer 1 count is checked by the scaling test (4, 8, 12, 16 and 24 NPCs, naive and full versions).

## 3. Sequences

The playable game has four on-foot sequences (S1 to S4) between an opening and an ending cutscene.

| Sequence | Gameplay | What the player sees and hears | Event that ends it |
| --- | --- | --- | --- |
| **Opening cutscene** (~2 min) | None | Opening card (Historical_Context_840.md §10). The Kyrgyz host gathers on the steppe outside Ordu-Baliq. An unnamed commander **[F]** gives a short subtitled speech: hold the field until a Uyghur ally inside opens the main gate **[F]**. Horns, then the charge begins (cutscene, Sequencer camera moves). | Cut to gameplay |
| **S1 Field fight** (~3 min) | On foot, after the cutscene charge: reach-and-clear the defenders in the field before the gate. Layer 1 AI in S1 is defenders plus autonomous allies. | Wide open field, defenders' alarm drums and horns **[F]**, allies shouting. | Field cleared; allies form up before the gate |
| **S2 Gate** (~2 min) | On foot: reach-and-clear the defenders in front of the main gate. | Crowd roar rises; near-silence, then the gate opens **[F]**: the defection itself is [E], the opened gate is not. | Gate opens; allies visibly surge forward into the city |
| **S3 Streets** (~3 min) | The host splits into squads, one per street; the player follows one squad. Few defenders remain inside **[F]**. Reach-and-clear down the street; allies torch buildings at set points (scripted, visual only). | Light turns steadily orange; smoke thickens; distant shouts from other streets. Inspired by the burning of the city **[E]**, details **[F]**. | Squads converge in the courtyard of the main building |
| **S4 Courtyard duel** (~2 min) | Honour duel: allies and the commander's escorts form a ring and do not interfere. The player fights the fictional Uyghur garrison commander **[F]** with sword combo and timed parry. **Core: one phase.** | Tighter camera, quieter sound, ring of watching fighters. | Commander defeated; cut to ending (core) or to the finishing cutscene (stretch) |
| **Finishing cutscene** (~30 s, **stretch**) | None | Close fight with hands and knife; the Kyrgyz warrior prevails, shown with respect for the defeated commander, without gore or celebration. It must not read as the death of the Uyghur qaghan or of any real person (Historical_Context_840.md, rule C6). | Cut to ending |
| **Ending cutscene** (~1 min) | None | The city burns; the host stands silent in the firelight; ending card and source line (Historical_Context_840.md §10). Fleeing inhabitants in the distance only if approved and built. | End credits |

**Stretch additions to the duel (build only if the AI work is on schedule):** second phase with another weapon (for example a spear), shield parry, two-phase duel and finishing cutscene.

Weapons for both sides (sword, shield, spear, knife), clothing, armour, horse tack and the main building are **not yet researched** and need Dr. Lashkariev's advice before modelling or asset choice. Purchased animations fix the visible weapons, so check the weapon types before buying (Historical_Context_840.md, question 15).

## 4. Riding (stretch feature)

- **Base game:** the mounted charge appears only in the opening cutscene; S1 is played on foot. Whether the cutscene needs horse assets is still to be decided (see section 9).
- **If riding is built:** the player rides only in S1 on the purchased horse system, with its own rider character, and the swap to the on-foot character happens in a cutscene. After S1 everyone is on foot for the rest of the game.
- **Go/no-go:** build riding only if (1) the horse system is funded and (2) the AI work is on schedule at the end of February 2027 (Milestone 4, 28/02/2027). Otherwise S1 stays on foot.
- If built, the whole front line in S1 is mounted, with scripted allied riders (set charge paths, attack animations, Layer 2, not AI and not evaluated). The order is: mounted charge, field cleared, player's horse brought down (scripted, non-graphic), allies dismount, gate fight on foot (S2). On-foot defenders react to an approaching rider (turn toward it, brace or move aside, re-target after the dismount). This is an optional detail from v2.1, not a proposal requirement.
- Showing a mounted host as historical depends on question 13 in Historical_Context_840.md; until then it is [F] (cavalry mention is [U]).
- Record the source, licence and cost of every asset. Check engine version, skeleton and licence before buying.
- **Risk:** riding must be integrated with the camera, sword combat, checkpoints and defender AI. If it is not working, the fallback is the base game above.
- **Open conflict:** the proposal's requirements text says the supervisor already approved riding as a core feature, while its scope and FR11 list riding as stretch. This file follows the scope. Confirm with Dr. Rafi Ullah.

## 5. Making the AI visible to the player (never cut)

- Allies shout when they spot a target; defenders raise the alarm with drums and horns **[F]** (gameplay cue; see question 14).
- Allies visibly push forward when the gate opens.
- In S3, squads visibly split into different streets and regroup in the courtyard.
- Defenders visibly fall back to the next position when outnumbered.
- NPCs wait, circle and take turns instead of all attacking at once (attack tokens).
- In S4, the ring of fighters holds position and does not join the duel.
- A short sound or on-screen cue marks each new objective.
- If riding is built: defenders react to an approaching rider and switch targets when the player dismounts.

## 6. Atmosphere and audio

- **Light:** cold and pale on the field, turning orange in the streets as fires spread. Whether to show snow is undecided **[U]** (Historical_Context_840.md §7).
- **Sound:** war drums and horns (also the in-game alarm); a crowd roar that rises toward the gate; quiet in the duel; hoof thunder only if the charge or riding is shown.
- **HUD:** minimal: health and one objective line only.

## 7. Evaluation impact

The evaluation (proposal) compares three versions on the same maps, NPC counts, animations, combat, seeds and timeouts: (1) a scripted baseline, (2) a naive integration without the arbitration and recovery layer, (3) the full system. It uses 5 scenarios x 3 versions x 30 seeded runs = 450 paired runs on five scenario maps driven by an automated harness. The five scenarios are:

1. Detection and loss
2. Navigation disruption
3. Conflicting stimuli
4. Interrupted actions and invalid targets
5. Group coordination under load

Each is scored automatically from the AI event log against an oracle derived from the state-transition and priority tables. Computational overhead is measured separately on a stress map with 4 to 24 Layer 1 NPCs. Targets in the proposal (for example 90% correct) are preliminary proposals, not results; final values are frozen with a Git tag before the recorded runs. The scenario maps are test maps, separate from the narrative sequences S1 to S4. The v2 scenario "defenders react to a mounted player" is removed from the protocol; if riding is built it can be a playtest observation, not a scored scenario. The slides still show 4 scenarios and 80 runs and need updating.

## 8. What to keep cheap

- Fire as a few reusable placed effects, not a simulation.
- Cutscenes as simple Sequencer camera moves using the same characters as gameplay. MetaHumans are used only for the player and the Uyghur garrison commander.
- Allied riders (if built) are animation only.
- Civilians (if shown) use one simple flee behaviour.
- Layers 2 and 3 are built only after the AI, combat and test harness work.

**Cut order for visuals if time runs short:** distant mass, then ambient fighters, then fleeing civilians (move them to cutscenes only), then fire detail, then cutscene polish. The visible AI cues are never cut.

## 9. Open points for Dr. Lashkariev and the supervisor

For Dr. Lashkariev (numbers refer to Historical_Context_840.md section 12):
- Whether the books name the Kyrgyz leader of the attack, and whether he may be shown giving the speech (question 9).
- Whether the speech mentioning a defector opening the gate is acceptable as a fictional dramatization of the documented defection (question 1).
- Whether the books support showing the Kyrgyz attack on horseback, in the cutscene charge and optionally in S1 (question 13).
- Weapons for the duel, and clothing, armour, banners and horse tack for both sides (questions 4, 10, 11, 15).
- What the main building and courtyard can look like (question 5).
- Whether to show winter and snow (question 3).
- How to show the defenders and any fleeing inhabitants respectfully (question 12).
- Whether a drum and horn alarm is acceptable (question 14); how to stage the finishing cutscene, if built (question 16).

For the student to decide (not for Dr. Lashkariev):
- Whether the base-game cutscene charge shows horses (needs at least a basic horse asset and approval) or is staged without them.
