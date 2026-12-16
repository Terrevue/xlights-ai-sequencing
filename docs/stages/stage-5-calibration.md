# Stage 5: calibration

Draft for review. Not implemented.

Stage 5 turns the starting values in the parameter summary into fitted defaults, and tests whether the theory holds. It produces one file, `defaults.json`, and a report.

## Order of work

The blocks are ordered by how cheap their data is, not by their place in the theory.

| Order | Block | Fits | Data | Needs the real lights |
| --- | --- | --- | --- | --- |
| 1 | Tracking, and the provisional salience limit | w₇ to w₉, S max | Version pairs already in hand | No |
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
 "note": "too busy in chorus 2"}
{"type": "section_lead", "song": "parade", "section": 4, "named": "snare roll", "rater": "cb"}
{"type": "tap", "song": "parade", "time": 212.9, "rater": "cb"}
{"type": "tension", "song": "parade", "file": "ratings/parade_cb.npy", "rater": "cb"}
{"type": "staircase", "test": "salience_limit", "prop": "Megatree", "bpm": 128,
 "reversals": [0.42, 0.31, 0.38, 0.33], "rater": "cb"}
```

The free-text notes on version pairs matter. "Too busy" and "too flat" are the labels T2's falsification test needs.

## Sample sizes

| Block | Values fitted | Judgments needed | Basis |
| --- | --- | --- | --- |
| Tracking | 3 | About 45 version pairs | 15 per weight, rule of thumb |
| Importance | 3 | Every section of three songs, and all taps | About 30 sections |
| Tension | 4 | Three songs of continuous ratings | Thousands of frames, so not the limit |
| Perception | 6 | 6 to 8 reversals per staircase | Standard practice |
| Casting | Up to 10, fewer after overlapping terms are reduced | 15 per fitted weight | Rule of thumb |
| Holdout | 0 | 40 or more | At 40 pairs, chance reaches 70% under 1% of the time. At 20 it does so about 6% of the time |

The repository's worked examples probably hold fewer than 45 version pairs. If so, fit one tracking weight at a time against the other two held at 1, and say in the report that the block is under-powered.

## Method per block

1. **Tracking.** Score every version of every song. Fit the three weights by logistic regression on approved against rejected. Report each term's separate agreement rate as well, since each has its own falsification test. Report the two halves of T2 separately, against the "too busy" and "too flat" notes. Set the provisional salience limit to the highest salience any approved version sustains on any prop.
2. **Importance.** Fit b₁ and b₂ by maximizing how often the top-prominence layer is the named part. Then check the event ranking against the taps and adjust W.
3. **Tension.** Linear regression of the slider on the four components, per rater, with a short lag allowed for reaction time.
4. **Casting.** First compute all casting terms on the comparison set and measure how they move together. Keep one term from any set that moves as one. Fit the rest by logistic regression.
5. **Holdout.** A song used in no earlier block. The pairs are written before the model's predictions are computed.
6. **Perception.** One staircase per value. τ from rated impact after dims of four lengths. Then re-judge a sample of the preview pairs on the lights. Pairs whose verdict flips show which terms the preview misleads.

## Output

`defaults.json` holds, for every parameter: the value, whether it is published, fitted, or still a guess, the block that set it, the number of judgments behind it, an interval from resampling, and the date.

The report states, for each of the 20 axioms, one of: passed its test, failed its test, or not yet tested. A parameter still at its starting value is reported as a guess, never as a result.

## Likely misunderstandings

- **The holdout song is never used for fitting.** Not for one block, not to break a tie.
- **A weight near zero is a finding.** The term is cut and the axiom is marked as failed or redundant. It is not nudged back.
- **Calibration is one viewer on one display.** The report must say so on its first line until that changes.
- **Version pairs are not clean experiments.** The approved version differs from the rejected one in many ways at once. They can support the tracking weights. They cannot support the casting weights.
- **Every judgment records where it was viewed.** Preview and lights judgments are never pooled without that field.
- **Stage 5 does not edit formulas.** A failed axiom is reported and goes back to stage 1.

## Acceptance tests

1. **Recovery.** Generate synthetic judgments from known weights with noise. The fit recovers the weights to within the reported interval.
2. **Null.** Generate judgments at random. The fit reports weights whose intervals include zero, and the holdout reports agreement near 50%.
3. **Leak check.** The tooling refuses to fit if any holdout item appears in a fitting file.
4. The same data files give the same `defaults.json`, byte for byte.

## Open decisions

- **How much the lights change the verdicts.** Preview first is settled. The preview does not show absolute brightness or glare, so the brightness exponents and the salience limit are the least certain values. The re-judged sample in block 6 measures how much that matters.
- **More raters.** When to add a second person, and whether to fit per rater or pooled.
- **Refitting.** How often the defaults are refitted as new version pairs arrive.
