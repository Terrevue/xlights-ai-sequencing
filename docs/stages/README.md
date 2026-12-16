# Stages 2 to 5: overview

Draft for review. Nothing in this folder is implemented as specified. Each stage file says which existing scripts already cover part of it.

These drafts turn the stage 1 axioms (`../Light sequencing theory stage 1 axioms.md`, revision 9) into buildable specifications. They exist to settle interfaces and scope before code is written, so that work on different stages does not drift apart.

## What each stage does

| Stage | Input | Output | Decides |
| --- | --- | --- | --- |
| 2, prop model | Layout, one real distance, reference position | `props.json` | What each prop can deliver |
| 3, music model | Audio file | `song.json` | What the song asks for |
| 4, matching | `props.json`, `song.json`, and optionally a render | A cast with phrase-level targets, or a score for an existing render | Which prop carries what, and how well a render follows the song |
| 5, calibration | Comparisons, ratings, version pairs | `defaults.json` | The values of the free parameters |

Stages 2 and 3 are independent of each other. Stage 4 needs both. Stage 5 needs stage 4's scoring mode.

## What each stage must not do

Scope drift is the main risk, so the limits are stated outright.

- **Stage 2 does not know about music.** It never reads audio or a sequence.
- **Stage 3 does not know about the display.** It never reads the layout. It does not decide which prop gets a part.
- **Stage 4 does not write effects.** It produces a cast and phrase-level targets, which is the playbook's one-page plan with numbers a render can be checked against. Choosing effects, shaders, and imagery stays with the playbook and the person approving the plan.
- **Stage 5 does not change formulas.** It fits values. A formula that fails its test goes back to stage 1 as a revision.

## Shared conventions

- **Time.** Seconds as floats in JSON. Any per-frame array uses the 25 ms xLights frame grid, with frame k covering k × 25 ms up to (k + 1) × 25 ms. This matches `code/stems.py` and `code/review_lights.py`.
- **Ranges.** Every quantity the theory scales 0 to 1 is stored 0 to 1.
- **Symbols.** JSON keys use the names in the tables below, not Greek letters.
- **Sections.** One list of sections per song, made by stage 3. Every per-section value in any file refers to it by index.
- **Props, families, and groups.** A prop is one xLights model. A group is an xLights model group. A family is a set of props that play one role together, as in `code/review_families.py`. The theory treats a group or family as one prop whose illuminance and display share are the sums of its members.
- **Determinism.** The same inputs give the same output file, byte for byte. Any random seed is fixed and recorded in the output.
- **Provenance.** Every output file records the version of the theory, the version of the code, and the parameter file used.
- **Constants.** No threshold or cutoff is written into code. Each one is read from the defaults file, where the stage 1 table of implementation constants lists it.
- **Private data.** Renders, audio, sequence files, and raw judgment files stay out of the repository. Code reads them from a path set in local configuration. Tests that run in continuous integration use synthetic inputs only.
- **Runs for anyone.** A script in the repository must not import a module that is not in it. Today `code/review_lights.py` and `code/render_frames.py` import the private `yardmap` module, so they do not run for anyone else. Stage 2 closes that gap.

| Symbol | JSON key | Symbol | JSON key |
| --- | --- | --- | --- |
| θ | `angular_size_deg` | ℓ | `rel_level` |
| d | `distance_ft` | r | `register` |
| φ | `elevation_deg` | ν | `rate_hz` |
| ε | `eccentricity_deg` | u | `sustain` |
| ρ | `pixel_density_per_deg` | m | `metrical_level` |
| E max | `illuminance_max` | π | `prominence` |
| Ψ max | `weight_max` | I | `importance` |
| Ω | `display_share` | T | `tension` |
| Ψ̂ | `weight_rank` | M | `fullness` |
| H | `headroom` | k | `key_distance` |

## Points most likely to be misread

These are the places where a reasonable reading of stage 1 leads to the wrong build.

1. **A stem is not a layer.** Demucs gives four stems. The theory casts parts. Drums split into up to three layers, and two parts in one stem are two layers.
2. **Events are found in the full mix.** Searching inside stems misses a moment that the separator spread across several of them.
3. **Prominence and casting are per section.** A part's props can change from one section to the next.
4. **Display share is not rank.** Capacity (O1) and cast share (O4) use display share Ω. Only the metrical term (M1) uses rank.
5. **"Large" means large as seen.** A small prop near the viewer has a large share. Nothing in stage 2 uses a prop's physical size on its own.
6. **Color follows key areas, not chords.** A key area lasts at least a phrase.
7. **Level and lit area are separate channels.** Lighting more pixels at the same drive level moves lit area only.
8. **A prop carries a stack.** A background layer and often a highlight on top. When a highlight leaves, the prop drops to its background. It does not go dark while the bed still plays.
9. **Intensity is relative.** Stopping the motion can be the most intense move in a song. Fullness (T1) counts level and lit area only. Every other kind of change is scored as impact (T2), in either direction.
10. **Judgments are made on the xLights preview first.** The real lights are a refinement step.
11. **Fullness counts every layer of the song, weighted by its share of the song's sound.** A layer that is silent at that moment counts as 0. One instrument alone gives a fullness equal to its own share, not 1. Splitting a layer in two must not change fullness while both play.
12. **Musical channels are on fixed scales.** Nothing in the musical state is ranked against the song's own range. Only T2's range compensation η brings a quiet song up toward a loud one, and only part of the way.
13. **Visual fullness has a target below 1.** A display that reads as full is rarely a solid fill. T1 compares the lights with g full × musical fullness.
14. **A node is not always a pixel.** A flood is one node with the output of many pixels, lighting a whole wall.
15. **Version order is not verdict order.** A later version is not always the approved one. Pairs carry explicit labels.
16. **No term is a prohibition.** Every cost is graded. A whole-house flash is not a fault. T4 asks how much of the display's visual impact is lockstep, not whether any lockstep occurs. A flash that is an accent over other layers scores low. The same flash with nothing else going on scores high.
17. **A return is not a copy.** T3 expects the earlier look plus a small lift. An exact copy scores slightly worse than a deepened return, and a redesign scores much worse.
18. **A part is not the grid.** A prop that pulses on beats 1 and 3 is not playing the kick. T8 compares a prop's pulses with the part's own onsets, pushes and fills included.
19. **A part that is found need not be shown.** K is a ceiling. An accurate drum mapping can be wrong for a verse led by a voice. T8 scores cast parts only, and a cast part is followed by timing or by feel, as the cast says.
20. **Loudness is not the only shape.** A song can build with almost no change in level. T1 then asks for a flat display, and a flat display is wrong. T9 scores the build against cycles and peaks taken from the arrangement.
21. **A fade is not a texture.** A prop that brightens evenly is flat at every moment (O7). The build goes on a texture's brightness. A textured prop gives about half the light of a fill at the same setting, so the numbers do not carry over.
22. **The approach stays under the arrival.** A rising layer that fills the display before the peak leaves the peak no step. T9 reports the step onto each peak, and a step of zero or less is a fault whatever T7 says.
23. **Bars first.** Section boundaries sit on bar lines, and every change is timed to one. A boundary a beat off makes every change built on it a beat off.
24. **Display light is level times lit area.** The mean level of the lit pixels falls when a dim layer is added over the display. Read on its own it says the display emptied when it filled.
19. **An arrival is measured at the boundary.** T6 compares the beat before with the beat after. A crossfade that reaches the same look two bars later scores almost nothing.
20. **A build goes on top.** T7 looks for a steady ramp in any channel before a boundary. The section's own look keeps playing under it.
21. **Doubling is only charged when a part goes without.** O6 does not object to two props sharing a look. It objects to fewer looks than parts.
22. **The numbers are flags.** As in the playbook, every score points at a passage to look at. None of them proves that a sequence looks good.
