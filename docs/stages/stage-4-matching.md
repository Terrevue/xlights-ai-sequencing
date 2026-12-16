# Stage 4: matching

Draft for review. The scoring half is partly covered by the existing review scripts.

Stage 4 has two modes that share one set of formulas.

- **Score.** Given a rendered sequence, the song map, and the prop model, compute every cost term and say where the render departs from the theory.
- **Propose.** Given the song map and the prop model, produce a cast plan for a person to approve.

Build scoring first. It needs no decisions about effects, it runs on sequences that already exist, and stage 5 depends on it.

## What already exists

| Script | Already produces | Gap against the theory |
| --- | --- | --- |
| `code/review_lights.py` | Per family and frame, from a rendered `.fseq`: brightness, rise, change, lit share, jump share, mean color | Close to the display state. Needs luminance weighting, and a motion measure |
| `code/fullness.py` | Musical against visual fullness, jump counts | Visual fullness is half brightness and half lit share. T1 defines it over all four channels, weighted by display share |
| `code/review_audio.py` | Timing lag, dark and frozen passages, scale, dynamics, casting gaps | Good diagnostics. Not expressed as the theory's terms |

## Mode 1: score

### Inputs

`props.json`, `song.json`, a rendered `.fseq`, the song's palette with its home color, and `defaults.json`.

### Step 1: display state per family and frame

| Channel | Computed from the render |
| --- | --- |
| Level x₁ | Undo the output gamma. Take luminance Y per pixel. Average Y over lit pixels. Raise to the within-prop β |
| Color x₂ | Mean color of lit pixels, as a distance from the home color in hue and saturation, scaled so the farthest palette color is 1 |
| Motion x₃ | Open. See below |
| Lit area x₄ | Share of pixels above 10%, as `review_lights.py` does now |

Motion is the one channel with no settled measure. Two candidates:

- **Change not explained by level.** Mean absolute frame-to-frame pixel change, after removing the part caused by the whole prop getting brighter or dimmer. Cheap. Cannot tell a chase from a sparkle.
- **Pattern shift.** The spatial offset that best aligns one frame with the next, in pixels along the main axis, converted to degrees per second. Truer to the definition. Fails on effects that do not translate.

Start with the first, keep the second as a check, and state which was used in the output.

### Step 2: tracking terms

Compute T1, T2, and T3 as written in stage 1. Each also reports its worst passages:

- **T1:** every phrase where fullness in the music and in the lights move in opposite directions.
- **T2:** the visual changes with the largest unexplained impact, with time and family.
- **T3:** the return pairs with the largest gap between how different they sound and how different they look.

Plan-declared departures (anticipation, holding back, meaning over loudness) are read from an optional `exceptions` list of time windows and left out of T1.

### Step 3: casting terms

Scoring a render's casting needs to know which family carried which layer. Two sources:

- **Declared.** The build script or plan states the cast per section. Preferred.
- **Inferred.** For each family, the layer whose relative level its level channel tracks best over the section. Report the confidence. Below a threshold, report "no clear part" instead of guessing, which is itself a finding.

Then compute the six casting terms per assignment.

### Output: `score.json`

Every term, per section and for the whole song. Every assignment with its six terms. The worst passages for each tracking term. A one-page text summary that names the three largest costs in plain words, such as "the megatree carries the hi-hats in chorus 2: over the salience limit, and four levels too heavy for a beat-level part".

## Mode 2: propose

### Output: `cast.json` and a one-page plan

For each section:

- the cast: which family carries which layer, with the display share given to each;
- the clock for each family, from the layer's metrical level;
- the palette index from the key area;
- a budget for visual fullness, from musical fullness;
- the events in the section, each with the display share that should answer it;
- the returns: which earlier section this one repeats, and how much it may differ.

This is the playbook's plan step, filled in. It stops there. A person approves or changes it before anything is built.

### Method

1. Per section, list the cast layers and the bed.
2. Assign families to layers to minimize the summed casting cost. A layer may take several families. Its cast share should come close to its prominence.
3. The search is small: at most four layers and usually under a dozen families. Try every assignment of families to layers when that is feasible, and a greedy start with pairwise swaps when it is not.
4. Apply the persistence rule below.
5. Derive clocks, palette indices, budgets, and event responses.

### Persistence against per-section casting

Two playbook rules pull against each other, and stage 1 does not settle it:

- **L4:** one prop family per part, for as long as the part plays. The audience learns which prop is which instrument.
- **L2:** casting is per section. The dominant part of each section gets the most visible props.

Proposed reading, for review: repeating parts keep their family through the song. The lead role moves. The largest props belong to whichever layer has the highest prominence in the section, and a repeating part gives them up only when it is not the lead. This needs the owner's ruling before it is built, and probably one more axiom.

## Likely misunderstandings

- **Propose mode does not place effects.** No effect names, no shaders, no settings strings.
- **Scoring measures the render, not the effect list.** As in playbook Part 6.
- **A low cost is not approval.** The summary should say "no flags", never "good".
- **Costs are comparable within a song and a display.** They are not yet comparable between songs.
- **Inferred casts are guesses.** They are reported with their confidence and are never fed back in as if declared.

## Acceptance tests

1. **Small-prop crescendo.** A synthetic render with a crescendo on one small prop. The capacity term flags it. The same crescendo on a large group is not flagged.
2. **Near-prop drum.** A synthetic render with a constant beat pulse on the highest-share prop. The salience term flags it. The same pulse on a low-share prop is not flagged.
3. **Unexplained change.** A render with a whole-yard flash at a moment with no onset. T2 names that moment as its worst.
4. **Return.** A render whose second chorus copies the first scores near zero on T3. One with an unrelated second chorus scores high.
5. **Version pairs.** On the repository's worked examples, the approved version scores lower on the tracking cost than the version it replaced, in a clear majority of pairs. This is also the T1 falsification test.
6. **Propose then score.** A plan from propose mode, scored as a declared cast, has a casting cost no higher than the same sections with two families swapped.
7. The same inputs give the same files, byte for byte.

Tests 1 to 4 and 6 need no real song and should run in continuous integration.

## Open decisions

- **The motion measure**, as above.
- **Persistence**, as above.
- **Weights between sections.** Whether a long section counts for more than a short one in the sequence cost.
- **The bed.** Whether the bed is cast like a layer or always goes to whatever is left.
