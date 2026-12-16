# Stage 3: music model

Draft for review. Partly covered by existing scripts, listed below.

Stage 3 turns an audio file into the song map the theory needs: the time grid, sections, layers with their descriptors, prominence per section, events with importance, key areas, returns, tension, and musical fullness. It is the playbook's "Study" step, with every quantity defined.

## What already exists

| Script | Already produces | Gap against the theory |
| --- | --- | --- |
| `code/analyze_song.py` | Tempo, beats, bars, accents, energy curve, labeled sections | No phrase level. No key areas. Sections lack "what changed" as data |
| `code/stems.py` | Four Demucs stems, perceptual envelope per 25 ms frame, onsets per stem | Stems are treated as layers. No split of drums. No descriptors |
| `code/dynamics.py` | Kick-fitted grid, per-beat kick, bass, hats, vocal, loudness, centroid, section roles, risers, drops, vocal phrases | Tuned for dance music. Events limited to drops and risers |
| `code/vocals.py` | Pitch, notes, phrases, contour, repeated phrases, the hook, highlights | Vocal only. Repeats are not paired with a distance |
| `code/fullness.py` | Musical fullness M(t) as a plain mean over stems: silent stems count as 0, and a stem that is never audible is left out | Computed over stems, not layers. Every stem has equal weight, where axiom T1 weights each layer by its share of the song's sound |

Stage 3 should wrap and extend these, not replace them. The first job is one schema they all write into.

## Output: `song.json`

```json
{
  "theory_revision": 6,
  "duration_sec": 214.6,
  "grid": {
    "bpm": 128.0,
    "beats": [0.47, 0.94],
    "bars": [0.47, 2.34],
    "phrases": [0.47, 15.47],
    "subdivisions_per_beat": 2
  },
  "sections": [
    {"index": 0, "start": 0.47, "end": 30.47, "label": "verse", "world": "A",
     "leads": ["vocal"], "fullness_mean": 0.41, "fullness_peak": 0.58, "distance_from_home": 0.0,
     "changed": {"entered": ["kick"], "left": [], "loudness_db": 3.1, "key_distance": 0}}
  ],
  "key_areas": [{"start": 0.47, "end": 150.2, "key": "A minor", "key_distance": 0}],
  "key_distance_max": 2,
  "layers": [
    {"name": "kick", "stem": "drums", "register": 0.08, "rate_hz": 2.1, "sustain": 0.05,
     "metrical_level": 2, "melodic": 0.0,
     "active": [[15.47, 150.2]],
     "share": 0.21, "prominence": [0.0, 0.22, 0.18]}
  ],
  "bed": {"members": ["pad", "rhythm guitar"]},
  "events": [
    {"time": 212.9, "kind": "crash", "isolation": 0.98, "rarity": 1.0,
     "metrical_level": 5, "importance": 0.98, "recurs_with": []}
  ],
  "returns": [{"a": [45.5, 75.5], "b": [120.5, 150.5], "music_distance": 0.12}],
  "frames": {"step_ms": 25, "file": "song.frames.npz",
             "arrays": ["fullness", "activity", "timbre_distance", "harmony_distance", "musical_impact",
                        "tension", "onset_strength", "rel_level_per_layer", "energy_per_layer"]}
}
```

Per-frame arrays go in a companion `.npz` file, on the 25 ms grid. The numbers above are invented to show the shape of the file.

## Method

1. **Grid.** Beats and bars as now. The bar track comes first and everything after it is placed on it: on the second real song, boundaries found from harmony alone were a beat early throughout, and the bar track that corrected them came from a bar detector run by the display's owner. Fit to kick onsets where a kick exists, as `dynamics.py` does. Add phrases: group bars in fours or eights, choosing the length whose boundaries best match section boundaries and vocal phrase starts. Songs without a steady pulse get no grid for those passages, as the playbook says.
2. **Sections.** As now. Add the "what changed" fields and a world label, where sections of the same type share a world. After step 6, split any section where the lead changes, as below. Then refine every boundary to the half bar: move it to the nearest point where a layer enters or leaves, found from each layer's relative level in half-bar steps. Clustering whole bars put three boundaries of the first real song up to a bar from where the parts changed. Store the musical jump J at each boundary for T6.
3. **Layers (axiom L1).**
   - Start from stems. Split drums into kick, snare, and hats by classifying each hit, not by filtering the stem. Detect onsets in the whole drum stem, measure each hit's energy in a low band and a high band over its first 70 ms, and cluster the hits on the ratio of the two. A band filter does not work: a snare has low energy and a kick has a high click, so each band holds both. On the first real song the ratio fell into two groups two orders of magnitude apart.
   - Store every hit of every drum layer with its time and strength. T8 needs the onsets themselves, not only an envelope.
   - Within the "other" stem, separate parts by register band and onset pattern where two parts are clearly distinct. Where they are not, leave them as one layer.
   - A layer's active spans are where it is audible. Set the threshold from the quietest passage where the part still plays.
   - Run the residual check: full mix minus the sum of layers. Report any strong leftover energy.
4. **Descriptors per layer.** Relative level against its own 95th percentile while audible. Register from the spectral centroid on a log scale. Rate from onsets per second. Sustain from the ratio of held energy to onset energy. Melodic from pitch confidence and the share of frames with a single clear pitch.
5. **Metrical level per layer.** From the median gap between onsets, snapped to the grid: half a beat or less is 1, about a beat is 2, about a bar is 3, about a phrase is 4, longer is 5. For sustained layers, use the gap between changes in their envelope.
6. **Prominence (axiom L2).** Compute it per phrase first. Where a new layer takes the highest prominence and holds it for the minimum hold (2 phrases to start), split the section there. The new piece is a new section, or a variant of the same world. Where the lead changes and changes back inside that length, do not split: record both layers in the section's `leads`. Then compute prominence per section. The cast is the top K by prominence. The rest become the bed.
7. **Events (axiom L3).** Detect onsets in the full mix. For each, compute isolation in the window W. Cluster all onsets into kinds by the timbre of their first 100 ms, and take p as the kind's share of all onsets. Position is the highest metrical level the onset lands on. Then name the kind from the stem that holds most of its energy. Link events of the same kind at the same place in repeated sections.
8. **Key areas.** Chroma per phrase, matched to the Krumhansl and Kessler key profiles. Merge neighboring phrases with the same key. Key distance is steps around the circle of fifths from the home key, which is the key with the most total time.
9. **Returns.** Find passages with matching chroma and onset patterns, as `vocals.py` does for phrases. Align each pair and store how different they sound.
10a. **Cycles and peaks (axiom T9).** Group the sections into cycles, each ending in a peak, and store the bar of each peak. Do not look for peaks in the level: the second real song moves about 1 dB from its first verse to its peak. Look at the arrangement. In that song each peak is a drum fill followed by the lead voice at the top of its range on the bar the fill ends, and both can be measured: onset rate in the drum layer over the bar before, and the lead's pitch height times its level. This step is new and was done by ear in the second run.
10b. **The lead's phrases and peaks.** For a lead that is to be followed by feel, store its phrases from its level envelope over half-second windows, with each phrase's mean level, and its peaks scored by level times pitch height. Phrases shorter than about three seconds are not given a swell of their own: on the lights a two-second swell reads as a flash.
10c. **Who leads and what is held back.** Prominence does not settle it (stage 1, L2). The file carries an optional per-section `lead` and `withheld` list, filled by a person or left empty. Stage 4 casts from them when they are present.
10. **Tension (axiom M5).** The four components per frame. Roughness from the Plomp and Levelt curve summed over spectral peaks. Harmonic distance from the local key profile match.
11. **Fullness (axiom T1).** First each layer's share: its K-weighted energy at its loud level, divided by the sum over all layers. Then fullness is the relative level of every layer, weighted by share and summed, with a layer that is silent at that moment counted as 0. Store each section's mean and peak. O4 reads the mean and O1 reads the peak.
12. **Musical state and impact (axiom T2).** Four channels per frame. Level is fullness. Activity is onsets per second in the mix divided by the reference onset rate from the defaults file, capped at 1. Timbre distance is 1 minus the cosine similarity between the current spectral shape and its recent baseline. Harmony distance is the same for the pitch-class profile. Musical impact combines the four moves from baseline and is stored on its fixed 0 to 1 scale. Also store P, the song's 95th percentile of that impact. Range compensation is applied in stage 4, not here.
13. **Distance from home (axiom M4).** The home world is the one with the most total time. For every world, store how different it sounds from home, using the same distance as step 9, and its place in the order of those distances. Every section carries its world's values.

## Likely misunderstandings

- **Relative level is against the layer's own loud level.** It is not the layer's loudness in the mix. A quiet part playing at its loudest has relative level 1.
- **Isolation is against the mix.** It is the opposite convention from relative level, on purpose.
- **Prominence sums to 1 over the cast layers in a section.** The bed takes a share too.
- **A lasting change of lead makes a section boundary.** It is not enough to note it inside a section. Casting is per section, so the split is what lets the cast change.
- **Call and response does not.** Two parts trading phrases are one section with two leads. Splitting it would hand out a free recast every phrase.
- **Fullness is over all the song's layers.** Averaging only the layers that are sounding makes a lone instrument look like a full band.
- **Rarity uses kinds of sound, not stems.** One crash among 800 hi-hats is rare even though both are in the drum stem.
- **The home key is where the song spends the most time.** It is not the first chord.
- **Trust the ear over the stems.** The playbook's warning stands. Crowd noise, shared stems, and master fades all mislead per-stem measures. The residual check and the "active" threshold are the guards.

## Acceptance tests

1. **Synthetic crash.** A test track of steady hi-hats with one crash on the final downbeat. The crash is the top event with importance above 0.9. Every hi-hat scores below 0.05.
2. **Synthetic lead change.** A track where a melody passes from one instrument to another in the middle of an otherwise unchanged passage. A section boundary is placed at the handoff, within one bar, and the highest-prominence layer differs on each side.
3. **Synthetic call and response.** Two instruments trade one-phrase lines for eight phrases. No boundary is placed inside the passage, and the section lists both as leads.
4. **Synthetic handoff at equal loudness.** The same track as test 2, with the two instruments matched in loudness and onset rate. Musical impact at the handoff is among the largest in the track, carried by the timbre channel.
5. **Synthetic lone instrument.** A four-layer track where three layers drop out. Fullness falls to the remaining layer's share.
5a. **Split invariance.** The same track analyzed with one of its layers divided into two. Fullness is unchanged, to within rounding, wherever both halves play.
5b. **Quiet and loud.** Two synthetic tracks with the same structure, one with moves a quarter the size of the other's. The stored musical impact of the quiet track is about a quarter of the loud one's. It is not scaled up.
6. **Synthetic key change.** A track that moves up a fifth for its last section. One key area boundary is found, within one bar, with key distance 1.
7. **Fullness agreement.** On a real song, fullness over stems matches `fullness.py` output exactly when layers are set equal to stems and every share is set equal.
8. **Section naming.** On three real songs, the highest-prominence layer matches the part a listener names in at least 70% of sections.
9. **Tap test.** On the same songs, with as many model events as taps, at least 70% of taps are matched.
9a. **Synthetic drum pattern.** A kick and a snare synthesized on a known pattern with pushes and a fill, mixed into one drum track. Every hit is assigned to the right layer.
9b. **Synthetic half-bar entry.** A layer that enters half a bar before a bar line. The section boundary is placed at the entry, not at the bar line.
10. The same audio gives the same files, byte for byte.

Tests 1 to 6 use synthetic audio, need no human, and should run in continuous integration. Test 7 needs a real song and runs locally. Tests 8 and 9 are also stage 5 calibration data.

## Open decisions

- **How far to split the "other" stem.** A six-stem separator gives piano and guitar. Past that, splitting is unreliable.
- **Clustering onsets into kinds.** The number of kinds changes rarity. A fixed timbre distance threshold is the first thing to try. It is an implementation constant and belongs in the defaults file.
- **The timbre channel.** Which spectral description to use, and over how long a window, so that a change of lead registers and a drum fill does not swamp it.
- **Lyrics.** `vocals.py` and Whisper give word timings. The theory does not use meaning. The playbook does (L0, "meaning over loudness"). Word timings should be in the file even though no axiom reads them yet.
- **Genres.** `dynamics.py` assumes a kick. The schema must hold for songs with no drums at all.
