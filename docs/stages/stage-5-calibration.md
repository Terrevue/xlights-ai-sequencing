# Stage 5: calibration

Draft for review. Not implemented.

Stage 5 turns the starting values in the parameter summary into fitted defaults, and tests whether the theory holds. It produces one file, `defaults.json`, and a report.

## Order of work

The blocks are ordered by how cheap their data is, not by their place in the theory.

| Order | Block | Fits | Data | Needs the real lights |
| --- | --- | --- | --- | --- |
| 1 | Tracking check, and four provisional values | Nothing fitted yet. Sets S max, g full, g imp, and η provisionally | Labeled version pairs and approved sequences already in hand | No |
| 2 | Importance | b₁, b₂, W | Section naming and taps on three songs | No |
| 3 | Tension | a₁ to a₄ | Slider ratings on three songs | No |
| 4 | Casting | λ, g, w φ, w θ, w₁ to w₆ | Paired clips on the xLights preview | No |
| 5 | Holdout | Nothing. Pass or fail | 40 or more preview pairs on a fourth song | No |
| 6 | Perception, as refinement | τ, κ, S max, across-prop β, ρ s, n min | Staircases and matching | Yes, at the reference position, at night |

Blocks 1 to 3 can start as soon as stage 4's scoring mode and stage 3 exist. They need no new renders.

Blocks 1 to 5 produce the defaults that ship. Judgments are made on the xLights preview, which is what a person sequencing sees and which shows each prop's position and relative size. Block 6 needs the real display and is not required before the defaults ship. Until it runs, the perception values stay at their starting values.

## Data formats

Every judgment is one line in a JSON Lines file, so files can be appended and merged.

```json
{"type": "pair", "id": "p0041", "song": "parade", "rater": "cb", "date": "2026-12-20",
 "a": "clips/p0041_a.mp4", "b": "clips/p0041_b.mp4", "pick": "a",
 "differs_in": "cast: lead on megatree vs lead on arches", "viewed_on": "preview"}
{"type": "version_pair", "song": "parade", "rejected": "v12", "approved": "v13", "rater": "cb",
 "reasons": ["pacing"], "note": "too busy in chorus 2"}
{"type": "section_lead", "song": "parade", "section": 4, "named": "snare roll", "rater": "cb"}
{"type": "edit_diff", "song": "parade", "from": "v3", "to": "v3-edited", "rater": "cb", "at": 96.0,
 "change": "added", "what": "whole-display shader on the peak bar", "reason": "peak had no accent", "reason_from": "rater"}
{"type": "tap", "song": "parade", "time": 212.9, "rater": "cb"}
{"type": "tension", "song": "parade", "file": "ratings/parade_cb.npy", "rater": "cb"}
{"type": "rating", "song": "parade", "version": "v13", "section": 4, "effect_id": "E17", "rater": "cb",
 "score": 7, "verdict": "major_polish", "problem": "render", "note": "ring too small to see"}
{"type": "staircase", "test": "salience_limit", "prop": "Megatree", "bpm": 128,
 "reversals": [0.42, 0.31, 0.38, 0.33], "rater": "cb"}
```

Three rules for version pairs:

- **Labels are explicit.** `rejected` and `approved` name the versions. Version numbers say nothing about the verdict. A later version can be the one that was dropped.
- **Reasons are coded.** `reasons` takes one or more of: `fullness`, `pacing`, `timing`, `casting`, `texture`, `color`, `imagery`, `matrices`, `other`. The free-text note is kept beside it. "Too busy" and "too flat" are pacing.
- **A test uses only the pairs it can measure.** The tracking terms are checked against pairs coded `fullness`, `pacing`, or `timing`. A version rejected for its texture is no evidence about tracking either way.

## Ratings from ordinary work

Version pairs are scarce and mix many changes. A rating sheet gives cleaner data and costs the person sequencing nothing extra, because it is how they would give feedback anyway. The idea comes from another sequencer's published workflow.

- **Every effect or look carries an ID** in the build, and a timing track labels each section with its IDs.
- **Each ID gets a score from 1 to 10 and a verdict:** `no_edits`, `minor_polish`, `major_polish`, `rework`, `replace`, or `delete`.
- **Score and verdict together say what kind of problem it is.** A low score with a gentle verdict means the idea is right and the render is wrong. A high score with a harsh verdict means it renders well and is the wrong choice for that spot. The `problem` field records which: `render` or `idea`. Only `idea` ratings are evidence about the theory.
- **A style sampler is a designed experiment.** One section built several ways, each rated, gives comparisons that differ in one choice. That is the data the casting block needs and version pairs cannot supply.

Ratings are grouped by song and rater like every other judgment, and stay private with the rest.

## Edits as judgments

When the person sequencing edits a build by hand and saves it, the saved file is compared with the build it started from. This was the most useful data of the second real song: one edit gave seven lessons, each tied to a bar.

- **The comparison is mechanical.** Regenerate the build, then compare the two files effect by effect: added, removed, moved, and changed, per element and layer. Ignore differences the editor's own save introduces, such as the order of settings and the case of colour values.
- **Each difference is one `edit_diff` line.** `change` is `added`, `removed`, `moved`, or `changed`. `what` says what, in plain words. `at` is the time in seconds.
- **The reason is asked for, not assumed.** `reason_from` is `rater` when the person gave it and `inferred` when it was read from the difference. An inferred reason is put to the person before it is used. On the second song the reading was confirmed, and the person added reasons the comparison could not show.
- **Removals count as much as additions.** A row of accents deleted because they matched nothing in the song is a judgment about every accent of that kind.
- **An edit is not a verdict on what it leaves alone.** The person stopped where they chose to stop. Passages they did not touch may be approved or simply not reached.
- **Check the render against the file.** A render saved before the last edit shows effects that are no longer there.

Edit lines are grouped by song and rater and stay private with the rest. A table of counts by kind of change can be published.

## Where the data lives

| Kept private, outside the repository | Published in the repository |
| --- | --- |
| Audio, sequence files, renders, and preview clips | `defaults.json` and the report |
| Raw judgment files, with song names and notes | The fitting script |
| | A table of computed cost terms and the pick for each pair, with songs numbered and not named |

The published table lets anyone re-run the fit. It does not let them re-derive the cost terms, which need the private media. The tooling reads the private path from local configuration and refuses to write a judgment file inside the repository.

## Sample sizes

| Block | Values fitted | Judgments needed | Basis |
| --- | --- | --- | --- |
| Tracking | 3, when there is enough data | About 45 pairs spread over many songs | 15 per weight, rule of thumb |
| Importance | 3 | Every section of three songs, and all taps | About 30 sections |
| Tension | 4 | Three songs of continuous ratings | Thousands of frames, so not the limit |
| Perception | 6 | 6 to 8 reversals per staircase | Standard practice |
| Casting | Up to 10, fewer after overlapping terms are reduced | 15 per fitted weight | Rule of thumb |
| Holdout | 0 | 40 or more | At 40 pairs, chance reaches 70% under 1% of the time. At 20 it does so about 6% of the time |

The pairs in hand fall well short. A local count found about 26 adjacent pairs, 19 of them from two songs. Versions of one song are not independent, so the count that matters is closer to the number of songs. The tracking weights are therefore not fitted. They stay at 1, and block 1 is a check:

- For each tracking term, in what share of songs does the approved version score better than the rejected one, among pairs coded for a reason the term measures?
- Results are reported per song first, then across songs. Pairs are never pooled as if independent.
- When checking how stable a result is, whole songs are left out, not single pairs.

Fitting begins when pairs exist for enough songs that no two songs supply most of them.

## Method per block

1. **Tracking check.** Score every version of every song. For each term, report the per-song share of labeled pairs where the approved version scores better, using only pairs coded for a reason that term measures. Report the two halves of T2 separately, against the "too busy" and "too flat" notes. Set the provisional salience limit to the highest salience any approved version sustains on any prop, and the provisional impact gain to the level approved versions reach at their songs' biggest moments. Set the provisional fullness gain to the visual fullness approved versions reach in their fullest sections, divided by the musical fullness there, and report how much it varies between songs. Estimate η from the approved versions of the quietest and loudest songs in hand. With few songs that estimate is rough, and the report says so. Tally the rejection reasons across all pairs.
2. **Importance.** Fit b₁ and b₂ by maximizing how often the top-prominence layer is the named part. Then check the event ranking against the taps and adjust W.
3. **Tension.** Linear regression of the slider on the four components, per rater, with a short lag allowed for reaction time.
4. **Casting.** First compute all casting terms on the comparison set and measure how they move together. Keep one term from any set that moves as one. Fit the rest by logistic regression.
5. **Holdout.** A song used in no earlier block. The pairs are written before the model's predictions are computed.
6. **Perception.** One staircase per value. τ from rated impact after dims of four lengths. Then re-judge a sample of the preview pairs on the lights. Pairs whose verdict flips show which terms the preview misleads.

## Output

`defaults.json` holds, for every parameter: the value, whether it is published, fitted, or still a guess, the block that set it, the number of judgments behind it, an interval from resampling, and the date.

The report states, for each of the 28 axioms, one of: passed its test, failed its test, or not yet tested. A parameter still at its starting value is reported as a guess, never as a result.

The report also gives the tally of rejection reasons. It is the best guide to what the theory should cover next. If most rejections are for texture, color, or the matrices, those gaps come before any refinement of tracking.

## Likely misunderstandings

- **The holdout song is never used for fitting.** Not for one block, not to break a tie.
- **A weight near zero is a finding.** The term is cut and the axiom is marked as failed or redundant. It is not nudged back.
- **Calibration is one viewer on one display.** The report must say so on its first line until that changes.
- **Version pairs are not clean experiments.** The approved version differs from the rejected one in many ways at once. They can check the tracking terms. They cannot support the casting weights.
- **Version order is not verdict order.** Never infer which version was approved from its number.
- **Twenty pairs from two songs are not twenty observations.**
- **Every judgment records where it was viewed.** Preview and lights judgments are never pooled without that field.
- **Stage 5 does not edit formulas.** A failed axiom is reported and goes back to stage 1.

## Acceptance tests

1. **Recovery.** Generate synthetic judgments from known weights with noise. The fit recovers the weights to within the reported interval.
2. **Null.** Generate judgments at random. The fit reports weights whose intervals include zero, and the holdout reports agreement near 50%.
3. **Leak check.** The tooling refuses to fit if any holdout item appears in a fitting file.
4. **Reason filter.** Given pairs coded only `texture`, the tracking check reports "no usable pairs" and no result.
5. **Clustering.** Given 20 synthetic pairs from one song, the check reports one song, not 20 observations.
6. **Privacy.** The tooling refuses to write a judgment file or a render inside the repository, and the published table contains no song names.
7. The same data files give the same `defaults.json`, byte for byte.

## Open decisions

- **How much the lights change the verdicts.** Preview first is settled. The preview does not show absolute brightness or glare, so the brightness exponents and the salience limit are the least certain values. The re-judged sample in block 6 measures how much that matters.
- **More raters.** When to add a second person, and whether to fit per rater or pooled.
- **Refitting.** How often the defaults are refitted as new version pairs arrive.
