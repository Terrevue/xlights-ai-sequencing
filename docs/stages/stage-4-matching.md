# Stage 4: matching

Draft for review. The scoring half is partly covered by the existing review scripts.

Stage 4 has two modes that share one set of formulas.

- **Score.** Given a rendered sequence, the song map, and the prop model, compute every cost term and say where the render departs from the theory.
- **Propose.** Given the song map and the prop model, produce a cast and phrase-level targets for a person to approve.

Build scoring first. It needs no decisions about effects, it runs on sequences that already exist, and stage 5 depends on it.

## What already exists

| Script | Already produces | Gap against the theory |
| --- | --- | --- |
| `code/review_lights.py` | Per family and frame, from a rendered `.fseq`: brightness, rise, change, lit share, jump share, mean color | Close to the display state. Needs luminance weighting, and change separated from level |
| `code/fullness.py` | Musical against visual fullness, jump counts | Visual fullness is already half brightness and half lit share, as T1 defines it. Needs weighting by display share in place of pixel count, concordance in place of rank correlation, and the fullness gain |
| `code/review_audio.py` | Timing lag, dark and frozen passages, scale, dynamics, casting gaps | Good diagnostics. Not expressed as the theory's terms |

## Mode 1: score

### Inputs

`props.json`, `song.json`, a rendered `.fseq`, the song's palette with its home color, and `defaults.json`.

### Step 1: display state per family and frame

| Channel | Computed from the render |
| --- | --- |
| Level x₁ | Undo the output gamma. Take luminance Y per pixel. Average Y over lit pixels. Raise to the within-prop β |
| Color x₂ | Mean color of lit pixels, as a distance from the home color in hue and saturation, scaled so the farthest palette color is 1 |
| Motion x₃ | Activity. Mean absolute frame-to-frame change per pixel, after removing the part explained by the whole prop changing level, color, or lit area. Scaled by the most the prop can show |
| Lit area x₄ | Share of pixels above 10%, as `review_lights.py` does now |

Motion is activity, not kind. A chase and a sparkle of equal activity score the same. The channel is there so a start or a stop registers.

One diagnostic is stored beside it and feeds no cost term: **coherence**, the share of the change that one clean shift along the prop's main axis explains. High coherence means directed motion. Low coherence means texture. It is kept because the playbook treats texture separately, and it may earn a channel of its own later.

### Step 2: tracking terms

Compute T1 to T9 and O7 as written in stage 1. Each also reports its worst passages:

- **T1, fullness.** Scored by concordance, so the overall amount counts as well as the shape. Compares visual fullness with g full × musical fullness. Reports the mean gap between the two (too dim or too full overall), and every phrase where the two move in opposite directions. Level and lit area only.
- **T2, impact matching.** Visual impact is measured as a share of everything the display could do at once, not ranked against itself. Musical impact comes from `song.json` on its fixed scale, across level, activity, timbre, and harmony. Range compensation is applied here: divide by the song's P raised to the power η, and cap at 1. Two lists. Unexplained: the moments where the lights moved most beyond the music, with time and family. Missed: the moments where the music moved most beyond the lights.
- **T3, returns.** The return pairs with the largest gap between how different they look and how different they sound plus the lift. Reports exact copies and redesigns separately.
- **T4, lockstep.** Per phrase, the share of the display's visual impact that comes from lockstep moments, with each moment discounted by its event's importance. Also reports how often lockstep moments occur and the share of time they take. Lists the phrases where lockstep is most of what the display does.
- **T5, arc.** The grouping scale per section beside its fullness. Units are found by clustering families whose level and lit area move together.
- **T6, arrivals.** Per boundary: the musical jump, the visual jump within a beat each side, and the cost. Lists the boundaries with the largest musical jump and the least visual one. A boundary whose visual jump is near zero while a large one occurs within a bar of it is reported as a timing miss, with the offset.
- **T7, approach.** Per boundary: which channel ramps through the approach window, in which direction, and how steadily. Lists the big arrivals with no approach.
- **T8, part legibility.** Per cast layer, scored the way the cast says the part is followed. By timing: the share of its onsets answered, and the share of its props' pulses that land on it. By feel: the correlation of its phrase-level envelope with the state of its props. A layer the cast leaves out of a section is not scored there.
- **T9, build.** Display light per bar, as level times lit area summed by share. Per cycle: the direction from its first bar to the bar before its peak, and the step onto the peak, reported separately. Lists every peak whose step is zero or negative, and every family that leaves and returns inside a cycle.
- **O7, texture.** Per family and frame: lit, and flat when the spread of its lit pixels' level is under the evenness threshold. Reports the flat share of lit prop-time, discounted by event importance, and the longest flat spans. Also reports any heavy family lit on most of its pixels at a near-even level, as solid.
- **Sudden falls.** Any moment where the whole display's light falls by more than half within a third of a second outside a declared release. Like the blanked-props check, this is a check on the render. On the second real song it found five blackouts caused by how effects on a whole-display group combine with the props under them. None was visible in the effect list.
- **Stale render.** Compare the render's time stamp with the sequence's. A render older than the last edit is refused. On the second real song a stale render kept showing flashes that had already been deleted.
- **Blanked props.** Any family whose level falls to zero for under two seconds while its section's look is still declared as playing. This is a check on the render, not a term of the theory. On the first real song it caught an effect on a large group that darkened the roof at every arrival.
- **Comfortable speed (M2).** Where the coherence diagnostic shows directed motion, measure the crossing time and flag any family crossed faster than its comfortable speed, and any calm section whose motion runs at the speed of its fastest notes.

Plan-declared departures (anticipation, holding back, meaning over loudness) are read from an optional `exceptions` list of time windows and left out of T1.

### Step 3: casting terms

Scoring a render's casting needs the stack on each family: which layers it carried, and in what fractions. Two sources:

- **Declared.** The build script or plan states the cast per section. Preferred.
- **Inferred.** Fit each family's display state as a mix of the layers' relative levels over the section. The mix weights are the cast fractions. Report the fit quality. Below a threshold, report "no clear part" instead of guessing, which is itself a finding.

Then compute the six casting terms per layer and prop, and the distinct parts term (O6) per section. O6 is computed only from a declared cast.

### Output: `score.json`

Every term, per section and for the whole song. Every stack with its fractions and the six terms. The worst passages for each tracking term. A one-page text summary that names the three largest costs in plain words, such as "the megatree's highlight is the hi-hats in chorus 2: over the salience limit, and three levels too heavy for a beat-level part".

## Mode 2: propose

### Output: `cast.json` and a one-page plan

Per section:

- **The stacks.** For each family, the layers it carries and the fraction each takes. The largest fraction is the highlight.
- **The palette index,** from the section's musical distance from home.
- **The returns.** Which earlier section this one repeats, and how much it may differ.

Per phrase, for each family, targets in display-state terms:

- a range for level and for lit area, from the fullness budget;
- an amount of motion, and the number of beats per crossing where the motion is directed;
- the clock the family moves on, from its highlight's metrical level.

Per event: the time, the display share that should answer it, and the impact it should have.

This is the playbook's plan step, filled in, plus numbers a render can be checked against. It stops there. A person approves or changes it before anything is built.

### Why targets are per phrase

Targets are budgets and ranges, never per-frame curves. A per-frame level target would rebuild `code/stems.py`, where a prop's brightness simply is a stem. The playbook warns against exactly that. Within a phrase, how the target is met (which effect, which shape, which image) belongs to the playbook and the person building.

Scoring a build against its plan adds one check to mode 1: achieved against target, per phrase and family.

### Method

1. Per section, list the cast layers and the bed.
2. Choose the stacks: for every family, the layers it carries and their fractions, to minimize the summed casting cost. Each layer's cast share should come close to its prominence times the section's fullness. In a sparse section most of the display is left uncast.
3. Cast the bed like any other layer. It usually lands as background across many families, the largest included.
4. The search is small: at most four layers plus the bed, and usually under a dozen families. Start greedy from the highest-prominence layer and improve by moving fractions between families.
5. Derive palette indices, clocks, phrase targets, and event responses.

### Stacks and handoffs

Stage 1 settles how casts change between sections (axioms L2, O4, and T2).

- **A prop is not vacated when its highlight leaves.** It drops to its background.
- **A change of lead is a section boundary,** so every handoff has a musical cause.
- **A recast is a visual change.** T2 scores it. It costs nothing where the music changes and is penalized where the music does not.
- **What is lit follows what is sounding.** Cast shares sum to the section's fullness, not to 1. A lone instrument with no bed lights only its own props.
- **Returns bring their cast back.** T3 scores a returning section against its earlier look.

No separate persistence rule is implemented.

## Likely misunderstandings

- **Propose mode does not place effects.** No effect names, no shaders, no settings strings.
- **Targets are ranges per phrase.** Not envelopes per frame.
- **A family usually carries more than one layer.** A cast that gives every family exactly one layer is almost always wrong.
- **A cast does not have to use the whole display.** Leaving props uncast in a sparse section is correct, not a gap to fill.
- **Scoring measures the render, not the effect list.** As in playbook Part 6.
- **A low cost is not approval.** The summary should say "no flags", never "good".
- **Costs are comparable within a song and a display.** They are not yet comparable between songs.
- **Inferred casts are guesses.** They are reported with their fit quality and are never fed back in as if declared.

## Acceptance tests

1. **Small-prop crescendo.** A synthetic render with a crescendo on one small prop. The capacity term flags it. The same crescendo on a large group is not flagged.
2. **Near-prop drum.** A synthetic render with a constant beat pulse on the highest-share prop. The salience term flags it. The same pulse on a low-share prop is not flagged.
3. **Unexplained change.** A render with a whole-yard flash at a moment with no onset. The unexplained half of T2 names that moment as its worst.
4. **Missed change.** A render that holds still through the loudest arrival in the song. The missed half of T2 names that moment as its worst.
5. **Stop and swell.** A render that runs busy motion, then stops dead and swells on a big musical arrival. T2 scores it as a match, and T1 does not score it as a drop.
6. **Handoff.** Vocals give way to a solo while the bed keeps playing. A render where the vocal's prop falls to background scores lower cost than one where it goes fully dark.
7. **Handoff at equal loudness.** The same handoff with the two leads matched in loudness. The recast is not listed as unexplained.
8. **Timid and frantic.** Three renders of one song with identical timing: one matched, one at 30% of the matched amounts, one at three times the matched impact. The matched render scores best on both T1 and T2.
8a. **Textured and solid.** Two renders that follow the music equally well. One reaches g full of the display at the song's fullest point and the other reaches a solid fill. The first scores better on T1.
8b. **Quiet song.** A render that answers a quiet song's biggest moment with the whole display at full impact. With η below 1, the unexplained half of T2 flags it.
9. **Lone instrument.** One layer sounding alone, with a layer share of 0.2. Propose mode casts about a fifth of the display and leaves the rest uncast.
10. **Return.** Three renders of a second chorus: an exact copy of the first, the same look deepened, and an unrelated one. On T3 the deepened one scores best, the copy slightly worse, and the unrelated one worst.
10a. **Lockstep.** Three renders of one passage. Every family pulsing on every beat with nothing else scores near 1 on T4. The same whole-display pulse twice a bar, over families that carry their own motion between the hits, scores well under half. A single whole-display hit on the song's most important event scores near 0.
10b. **Arc.** A render with single props in the sparse sections and large groups in the full ones scores better on T5 than the same looks with the grouping reversed.
10c. **Comfortable speed.** A chase crossing the heaviest family in half its comfortable time is flagged. The same chase on a light family is not.
10d. **Crossfade and cut.** Two renders of one boundary with the same looks either side: one cuts on the boundary and one crossfades over two bars. T6 scores the cut lower. The same pair at a boundary with almost no musical jump scores the two equally.
10e. **Late cut.** The cut render shifted one bar late. T6 reports it as a timing miss with the offset.
10f. **Build.** Two renders of the bars before a big arrival: one holds its look and one adds a rising layer over it. T7 scores the second lower.
10g. **Grid and part.** A synthetic kick with pushes off the beat. A prop pulsing on beats 1 and 3 scores under 0.6 on T8. The same prop pulsing on the kick's onsets scores above 0.9.
10i. **Flat and textured.** Two renders of one verse: even fills with a brightness ramp, and the same ramp on a slow texture. O7 scores the first above 0.5 and the second under 0.1.
10j. **No step.** Two renders of one cycle with the same rise: in one an added layer brings the display to its peak light a bar early. T9 reports a step near zero for it and a positive step for the other.
10k. **Backwards verse.** A cycle whose verse opens brighter than it ends scores a direction near zero on T9.
10l. **Timing and feel.** A vocal layer cast by feel, on a prop that swells once per phrase, scores above 0.8 on T8. The same prop scored as a timing part scores low, and the report says which way it was scored.
10h. **Doubled props.** A declared cast for a three-part section in which the two heaviest props share a look. O6 charges 0.33. With the two props on different parts it charges 0.
11. **Propose then score.** A plan from propose mode, scored as a declared cast, has a casting cost no higher than the same sections with two families swapped.
12. The same inputs give the same files, byte for byte.
13. **Version pairs, local only.** On the private worked examples, read from the configured data path, the approved version of each labeled pair scores lower on the tracking terms than the rejected one, in a clear majority of songs. Only pairs rejected for fullness or pacing count. This is also the T1 falsification test.

Tests 1 to 12 use synthetic renders and should run in continuous integration. Test 13 needs private data and never runs there.

## Open decisions

- **Weights between sections.** Whether a long section counts for more than a short one in the sequence cost.
- **Target tolerances.** How far a render may sit outside a phrase target before the check flags it.
- **Stage 6.** Turning phrase targets into xLights effects is outside this stage. Whether it becomes a specified stage, or stays with the playbook and the build scripts, is not decided.
