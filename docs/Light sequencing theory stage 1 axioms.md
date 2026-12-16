# Light sequencing theory: stage 1 axioms

Dec 15, 2026 · Revision 2

## Purpose and scope

This theory predicts which light sequencing choices will feel right for a given song on a given display. Stage 1 states 13 axioms. Each one carries a formula, its free parameters, a calibration test, and a result that would disprove it.

The theory has two sides and a rule that joins them:

- **Musical demand.** What each layer of the song asks for: energy, register, rate, sustain, and tension.
- **Prop capacity.** What each prop can deliver, measured from the viewer's eye.
- **Matching.** A cost function that scores how well a prop fits a layer.

Starting values are published figures where research exists and stated guesses where it does not.

The theory is built to need very little from the person using it. They supply a layout, a song, and one real distance. Everything about the display is computed from those. The perception constants and the taste weights ship as defaults, fitted once by the maintainers and published with the theory.

Like music theory, this gives constraints and defaults, not taste. It explains why a choice fails more reliably than it says what to create.

Stage 1 covers no software. The prop model, the music analysis, and the matching engine belong to stages 2 to 4.

## Vocabulary and units

Every prop quantity is computed for one reference viewing position, as angles and light at the eye. Feet and pixel counts are inputs, not descriptors. No light meter is needed.

### Prop quantities

| Quantity | Symbol | Definition | Unit |
| --- | --- | --- | --- |
| Angular size | θ | 2 × atan(s / 2d), for largest dimension s at distance d | degrees |
| Distance | d | Reference position to the prop's center, from the layout and one real distance that sets its scale | feet |
| Relative luminance | Y | Brightness of a color at a drive level, after gamma (axiom P1) | 0 to 1 |
| Illuminance at the eye | E | Computed: pixel count × Y × the controller's brightness limit ÷ d² | relative |
| Perceived weight | Ψ | E raised to the power β (axiom P1) | relative |
| Headroom | H | How far the prop can move in each channel of the display state (axiom O1), scaled so the whole display is 1 | 0 to 1 per channel |
| Angular pixel density | ρ | Pixel count along the main axis divided by θ | pixels per degree |
| Elevation angle | φ | atan((h − eye height) / d), for prop center height h | degrees |
| Eccentricity | ε | Angle between the prop and the center of the display | degrees |

A group of props acts as one prop. Illuminance adds, so E for a group is the sum of its members.

Only relative illuminance matters, because headroom is scaled across the whole display. The calculation treats every pixel as an equal point source. Pixel types that differ in output need a per-type factor, which starts at 1.

### Display state

A prop's state at any moment has four channels. Each is scaled 0 to 1.

| Channel | Symbol | Definition |
| --- | --- | --- |
| Brightness | x₁ | Perceived weight Ψ of the prop right now |
| Color | x₂ | Distance of the current color from the song's home color, in hue and saturation |
| Motion | x₃ | Speed of the pattern across the prop, in degrees per second, scaled by the motion window (axiom P3) |
| Lit area | x₄ | Share of the prop's pixels that are on |

Intensity can be carried by any channel. A dark yard turning blue is a move in brightness and color. A sudden static swell after busy motion is a move in motion and brightness.

### Musical layer descriptors

A layer is one separable part of the song, such as the kick, the bass, a vocal, or a pad.

| Quantity | Symbol | Definition | Range |
| --- | --- | --- | --- |
| Energy | e(t) | Perceived loudness of the layer over time | 0 to 1 |
| Register | r | Spectral centroid on a log frequency scale | 0 (low) to 1 (high) |
| Rate | ν | Onsets per second | Hz |
| Sustain | u | 0 for percussive hits, 1 for held sounds | 0 to 1 |
| Metrical level | m | Subdivision, beat, bar, or section | 1 to 4 |
| Tension | T(t) | Song-level tension (axiom M5) | 0 to 1 |

## Perception axioms

These four axioms describe how the eye responds to light, independent of any music.

### P1. Brightness compression

**Statement.** Perceived brightness grows as a power of light output, with an exponent below 1.

```latex
\Psi = E^{\beta}, \qquad \text{output} = \left(\frac{v}{255}\right)^{\gamma}
```

```latex
Y = 0.2126\,R + 0.7152\,G + 0.0722\,B, \qquad E = \frac{N \cdot Y \cdot b}{d^{2}}
```

R, G, and B are the output of each color channel after gamma. N is the pixel count, b is the controller's brightness limit from 0 to 1, and d is the distance to the viewer. Equal drive levels therefore do not count as equally bright: full blue carries about a tenth of the weight of full green.

**Free parameters.** β, start 0.33 for props 5 degrees or wider and 0.5 for point-like props. γ, start 2.2, the WLED default. LED strip guides often use 2.8. The three luminance weights are fixed at the published values for standard display primaries. LED primaries differ somewhat, so they are an approximation.

**Calibration.** Show a prop at a fixed level, then adjust it until it looks half as bright. Repeat at several levels. Fit β from the ratio of the computed illuminance at the two levels.

**Falsified if.** A linear fade is judged smoother than a gamma-corrected fade.

### P2. Relative intensity

**Statement.** The impact of a lighting event depends on how far the display state moves from its recent baseline, not on its absolute level. This holds in every channel: brightness, color, motion, and lit area.

```latex
A(t) = \sqrt{\sum_{j=1}^{4} \alpha_j \left(x_j(t) - B_j(t)\right)^2}, \qquad \tau_j \frac{dB_j}{dt} = x_j(t) - B_j(t)
```

Each channel keeps its own baseline. A move away from the baseline has impact in either direction, so stopping the motion after a busy passage counts as much as starting it after a still one.

**Free parameters.** τ₁ to τ₄, the baseline time constant for each channel. Start 2 seconds each (guess). Published adaptation components for brightness run from under 0.1 seconds to about 20 seconds, so only the test can set them. α₁ to α₄, the channel weights. Start 1 each.

**Calibration.** Render the same chorus hit after dims lasting 0, 0.5, 1, and 2 beats. Rate the impact of each. Fit τ₁ to the ratings. Repeat with a color hold before a color change, and with stillness before a burst of motion, for the other channels. Fit the channel weights from paired comparisons of hits that move one channel each.

**Falsified if.** A dim before the hit does not raise its rated impact. Or a static hold after busy motion is rated no more striking than the same hold after stillness.

### P3. Apparent motion window

**Statement.** A chase reads as motion only when the time between steps falls inside a window. Korte's third law ties the window to the angular spacing of the steps, though later studies dispute how.

```latex
\Delta t_{min} \le \Delta t \le \Delta t_{max}, \qquad \omega = \frac{\Delta\theta}{\Delta t}
```

**Free parameters.** Δt min, start 30 ms. Δt max, start 200 ms. Both come from two-flash experiments, where motion looks best near 60 ms. Multi-step chases look best at much shorter intervals, so these are outer bounds.

**Calibration.** On one near prop and one far prop, speed a chase up until it smears into a line. Then slow it until it breaks into separate blinks. Record both limits.

**Falsified if.** The limits on the two props agree in pixels per second and not in degrees per second.

### P4. Salience

**Statement.** A prop draws attention in proportion to the size of its repeated change times its repetition rate, weighted by how heavy the prop is. Position in the visual field can raise or lower it.

```latex
S = \Psi_{max} \cdot A_{pulse} \cdot \nu \cdot (1 + \kappa\,\varepsilon)
```

A pulse is the impact of one repetition, from P2, so a repeated change in color, motion, or lit area counts as well as one in brightness. Ψ max is the prop's perceived weight at full output.

**Free parameters.** κ, start 0. Studies disagree on whether flicker sensitivity rises or falls away from the center of view, so the test sets its sign. S max, the comfort limit, set only by test.

**Calibration.** Pulse a prop on the beat. Raise the pulse depth until it becomes distracting, then lower it until it is not. Repeat at two tempos, on a central prop and a peripheral prop.

**Falsified if.** The tolerable pulse depth is the same for light props and heavy props.

## Mapping axioms

These five axioms translate musical structure into time, motion, position, color, and contrast.

### M1. Metrical hierarchy

**Statement.** Lighting changes land on the metrical grid, and bigger changes belong to higher metrical levels.

```latex
t_k = t_0 + \frac{60\,k}{\text{BPM}\cdot q}, \qquad \Delta\Psi_{m+1} = \lambda\,\Delta\Psi_{m}
```

Here q is subdivisions per beat, and m runs from subdivision up to section.

The same hierarchy applies to props. Light props suit low metrical levels and heavy props suit high ones. The mismatch between a layer and a prop is:

```latex
C_{met} = \left\lvert \frac{m - 1}{3} - \hat{\Psi} \right\rvert
```

The hatted Ψ is the prop's rank by perceived weight at full output, scaled 0 for the lightest prop to 1 for the heaviest. A kick on the beat (m = 2) fits a light prop. A section-long pad (m = 4) fits the heaviest.

**Free parameters.** λ, the size ratio between adjacent levels. Start 2.

**Calibration.** Paired comparisons of one passage rendered with λ at 1, 2, and 4.

**Falsified if.** λ = 1 is preferred as often as the larger values.

### M2. Tempo-locked motion

**Statement.** Motion looks musical when a pattern crosses its prop in a whole number of beats.

```latex
I(x,t) = f\!\left(t - \frac{x}{v}\right), \qquad v = \frac{L \cdot \text{BPM}}{60\,n}
```

L is the prop length, n is beats per crossing, and f is the pulse shape.

**Free parameters.** n, chosen from 1, 2, 4, or 8. Sync tolerance δ, start 45 ms when light lags sound and 125 ms when light leads. Both are broadcast detection thresholds.

**Calibration.** Offset a chase from the beat in 10 ms steps until it looks early or late.

**Falsified if.** Chase speeds unrelated to the tempo are rated as equally musical.

### M3. Register to elevation and size

**Statement.** High-pitched layers fit props that are high and small. Low-pitched layers fit props that are low and large. The size half of the rule applies in proportion to how sustained the layer is.

```latex
D_{reg} = w_{\varphi}\,\lvert r - \hat{\varphi} \rvert + w_{\theta}\,u\,\lvert r - (1 - \hat{\theta}) \rvert
```

Hatted values are scaled 0 to 1 across the display. u is the layer's sustain.

A held bass note or a low pad wants a large prop. A kick drum is just as low, but it is percussive (u near 0), so the size term drops out and the metrical term from M1 places it on a light prop. Without the sustain factor the two terms pull a low, fast layer in opposite directions.

**Free parameters.** Two weights, one for elevation and one for size. Start 1 each.

**Calibration.** Paired comparisons with the bass and treble layers swapped between high and low props.

**Falsified if.** Either weight fits to zero or below. That term is then cut.

### M4. Harmony to hue

**Statement.** Distance from the home color tracks harmonic distance from the home key, and stays inside the song's palette. This is the most speculative axiom.

```latex
j = \operatorname{round}\!\left((K - 1)\cdot\min\!\left(1, \frac{\lvert k \rvert}{k_{max}}\right)\right), \qquad \text{color} = c_j
```

The palette is an ordered list of K colors, from the home color c₀ to the most distant color. k counts steps around the circle of fifths from the home key. The palette can hold two colors or twenty. The rule only decides which of them is in use.

**Free parameters.** The palette and its order, an artistic choice per song. k max, the harmonic distance that reaches the far end of the palette. Start 6, the farthest point on the circle of fifths.

**Calibration.** Paired comparisons of one passage: harmony-driven hue changes against random hues at the same moments.

**Falsified if.** The random version is preferred as often.

### M5. Tension curve

**Statement.** One tension curve per song combines loudness, event density, harmonic distance, and roughness. Rising tension moves the display away from its home state. Resolution returns it.

```latex
T(t) = a_1\,\ell(t) + a_2\,\nu(t) + a_3\,d_h(t) + a_4\,R(t)
```

The home state is the home palette, full symmetry, and steady motion.

**Free parameters.** Four weights, start 0.25 each.

**Calibration.** Listen with the lights off and move a slider to track felt tension. Fit the weights by linear regression.

**Falsified if.** The fitted curve explains less than half the variance in the slider ratings.

## Orchestration axioms

These four axioms decide which prop carries which layer. They are where demand meets capacity.

### O1. Capacity covers demand

**Statement.** A layer can only be carried by a prop or group whose headroom covers the layer's energy swing. Headroom is counted across all four channels of the display state.

```latex
C_{cap} = \max\left(0,\; g\,\Delta e - H\right), \qquad H = \frac{\sum_j \alpha_j H_j}{\sum_j \alpha_j}
```

The channel headrooms are:

- **Brightness.** Ψ at full output minus Ψ at the dimmest usable level, scaled so the whole display is 1.
- **Color.** 1 for a full-color prop, 0 for a single-color prop.
- **Motion.** 1 when the prop has enough steps to show motion (axiom O3), 0 otherwise.
- **Lit area.** 1 minus 1 over the pixel count. A single flood has none.

A small prop cannot carry a crescendo alone. Grouping small props adds their illuminance and raises the brightness headroom. A prop with little brightness headroom can still carry energy through motion, color, or lit area.

**Free parameters.** Gain g, start 1. The channel weights α come from P2.

**Calibration.** Render one crescendo on groups of increasing headroom. Find where it stops reading as a crescendo. Repeat with the crescendo carried by motion alone and by lit area alone.

**Falsified if.** A crescendo on a low-headroom prop is rated equal to one on a high-headroom group. Or a crescendo carried only by motion or lit area never reads as a crescendo.

### O2. Salience budget

**Statement.** A sustained rhythmic layer must keep each prop's salience under the comfort limit.

```latex
C_{sal} = \max\left(0,\; S - S_{max}\right)
```

A close prop has high perceived weight, so a constant drum pulse on it exceeds the limit. The fix is a lighter prop or a shallower pulse.

**Free parameters.** None new. It uses S max and κ from P4.

**Calibration.** Paired comparisons of a steady rhythm on props the model places under and over the limit.

**Falsified if.** Steady rhythm is preferred on props the model flags as over the limit.

### O3. Effect vocabulary

**Statement.** Pixel density sets which effects a prop can carry. Dense props read as surfaces. Sparse props read as points.

```latex
\text{surface if } \rho \ge \rho_s, \qquad \text{motion if steps} \ge n_{min}
```

The vocabulary term C voc is 1 when an effect needs a capability the prop lacks, and 0 otherwise.

**Free parameters.** Surface threshold, start 2 pixels per degree (guess). Minimum motion steps, start 8 (guess).

**Calibration.** View the same image effect and the same chase on props of different density. Mark where each stops being readable.

**Falsified if.** Readability depends on pixel count alone and not on viewing distance.

### O4. Matching cost

**Statement.** The best assignment of layers to props minimizes the weighted sum of all mismatch terms.

```latex
\text{Cost}(L,p) = w_1 C_{cap} + w_2 C_{sal} + w_3 D_{reg} + w_4 C_{met} + w_5 C_{voc}
```

```latex
P(A \succ B) = \frac{1}{1 + e^{-(\text{Cost}_B - \text{Cost}_A)}}
```

C met is the gap between a layer's metrical level and the prop's weight rank, defined in M1.

**Free parameters.** Five weights, start 1 each.

**Calibration.** About 100 paired comparisons of 10-second clips, fitted by logistic regression.

**Falsified if.** On a held-out song, the model agrees with the viewer's picks less than 70% of the time. Chance is 50%.

## Parameter summary

The theory has 33 free parameters. Eighteen are constants or per-song choices, and fifteen are weights fitted by regression. All of them ship as defaults except the palette, which is chosen per song. Nothing in this table is measured by the person using the theory.

| Symbol | Axiom | Meaning | Start | Basis | Method |
| --- | --- | --- | --- | --- | --- |
| β | P1 | Brightness exponent | 0.33 for props 5 degrees or wider, 0.5 for point-like props | Published | Half-brightness matching |
| γ | P1 | Output gamma | 2.2 | WLED default | Fade smoothness check |
| τ₁ to τ₄ | P2 | Baseline time constant for each channel | 2 s each | Guess, no direct research | Rated impact after dims, holds, and stillness |
| α₁ to α₄ | P2, O1 | Channel weights | 1 each | Guess | Paired comparisons |
| Δt min | P3 | Fastest step that reads as motion | 30 ms | Published, two-flash | Staircase |
| Δt max | P3 | Slowest step that reads as motion | 200 ms | Published, two-flash | Staircase |
| κ | P4 | Field position effect on salience | 0 | Research unsettled | Staircase at two positions |
| S max | P4, O2 | Salience comfort limit | None | Test only | Staircase |
| λ | M1 | Change ratio between metrical levels | 2 | Guess | Paired comparisons |
| δ lag | M2 | Tolerance when light lags sound | 45 ms | Published, broadcast | Staircase |
| δ lead | M2 | Tolerance when light leads sound | 125 ms | Published, broadcast | Staircase |
| w φ, w θ | M3 | Elevation and size weights | 1 each | Direction published, size a guess | Logistic regression |
| Palette | M4 | Ordered colors, home color first | Per song | Artistic choice | None |
| k max | M4 | Harmonic distance that reaches the end of the palette | 6 | Guess | Paired comparisons |
| a1 to a4 | M5 | Tension curve weights | 0.25 each | Guess | Linear regression |
| g | O1 | Demand gain | 1 | Guess | Paired comparisons |
| ρ s | O3 | Surface density threshold | 2 pixels per degree | Guess | Readability test |
| n min | O3 | Minimum motion steps | 8 | Guess | Readability test |
| w1 to w5 | O4 | Cost weights | 1 each | Guess | Logistic regression |

## Who supplies what

The inputs fall into three groups, and only the first involves the person using the theory.

- **Supplied by the user.** The xLights layout, the song, and one real distance that sets the layout's scale, such as from the house to the street.
- **Computed per display.** Every prop quantity: distance, angular size, elevation, eccentricity, pixel density, illuminance, perceived weight, and headroom.
- **Shipped as defaults.** The perception constants and the fitted weights in the parameter summary.

## Calibration protocol

The maintainers run calibration once to produce the shipped defaults. Users do not run it. It has eight steps, from the computed prop model to a pass or fail test on an unseen song.

The first source of fitting data is existing work: version histories of finished sequences, where an earlier version was rejected and a later one approved. Each such pair is a paired comparison that costs no new effort. Steps 4 to 6 fill in what those histories cannot settle.

1. **Fix the reference position.** Pick the spot where most viewers stand or park, and record one real distance from it.
2. **Compute each prop's light.** From the layout, derive each prop's distance. Compute its illuminance from pixel count, color, controller brightness limit, and distance (axiom P1).
3. **Compute the descriptors.** Derive angular size, perceived weight, headroom, pixel density, elevation, and eccentricity for every prop and group.
4. **Run the perception tests.** Half-brightness matching for β. Staircases for the motion window, the sync tolerance, κ, and the salience limit.
5. **Rate tension.** Track felt tension with a slider on three songs, lights off. Fit the four tension weights.
6. **Run paired comparisons.** Render about 100 pairs of 10-second clips across the same three songs. Each pair differs in one design choice. Pick the better clip.
7. **Fit and prune.** Fit the cost weights by logistic regression. Cut any term whose weight lands near zero.
8. **Test on a held-out song.** Predict at least 40 new pairs on a fourth song. The theory passes at 70% agreement or better. With only 20 pairs, 70% is too close to what chance can produce.

A failed test is useful. The pairs the model gets wrong show which axiom is missing or mis-weighted.

## Open questions and next stages

Six gaps remain in stage 1, and the first one blocks realistic starting values.

- **Reference viewing position.** One real distance from the viewing spot is not yet recorded. It sets the scale of the whole prop model.
- **Viewer spread.** Viewers in cars and on foot see different angles. The plan is to compute at the reference position, then check the nearest and farthest spots.
- **Hue and brightness.** P1 now weights colors by luminance. Saturated colors also look brighter than their luminance predicts, and that is not yet modeled.
- **Prop interactions.** A bright prop beside a dim one changes how the dim one reads. No axiom covers this yet.
- **Whole-display terms.** The matching cost scores one layer on one prop. Nothing yet scores the display as a whole, such as total salience across props or consistency within a section.
- **One viewer.** The first defaults are fitted to one person's judgments. Other viewers may weigh the terms differently, so later fits should pool more people.

The remaining stages build on these axioms:

1. **Stage 2, prop model.** Compute the prop descriptors from the xLights layout and one real distance.
2. **Stage 3, music model.** Extract beats, sections, layer descriptors, and the tension curve from audio.
3. **Stage 4, matching rules.** Implement the cost function and produce layer-to-prop assignments.
4. **Stage 5, calibration.** Fit the first defaults from existing version histories, run the protocol for the rest, and revise the axioms that fail.

## Sources

These sources back the published starting values and the mapping directions.

- [Stevens's power law](https://en.wikipedia.org/wiki/Stevens%27s_power_law): brightness exponents of 0.33 for a 5 degree target and 0.5 for a point source (P1).
- [Relative luminance](https://en.wikipedia.org/wiki/Relative_luminance): luminance weights for red, green, and blue with standard display primaries (P1).
- [WLED LED settings](https://kno.wled.ge/features/settings/): default gamma value of 2.2 (P1).
- [Adafruit, LED tricks: gamma correction](https://learn.adafruit.com/led-tricks-gamma-correction): gamma of 2.8 for LED strips, chosen by eye (P1).
- [Rinner and Gegenfurtner, 2000](https://www.allpsych.uni-giessen.de/karl/pdf/30.cadap.pdf): fast and slow components of visual adaptation (P2).
- [Stroboscopic movement figure](https://edisciplinas.usp.br/mod/resource/view.php?id=4445784): two-flash timing for no motion, best motion, and partial motion (P3).
- [Burt and Sperling, 1981](https://core.ac.uk/download/284629767.pdf): multi-step motion peaks at much shorter intervals than two-flash motion (P3).
- [Gepshtein and Kubovy, 2007](https://www.salk.edu/wp-content/uploads/2015/11/Gepshtein_Kubovy_JoV2007.pdf): the dispute over Korte's third law (P3).
- [elaTCSF flicker model](https://arxiv.org/html/2503.16759v1): conflicting results on flicker sensitivity away from the center of view (P4).
- [ITU-R BT.1359-1](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1359-1-199811-I!!PDF-E.pdf): detection thresholds for sound and picture timing (M2).
- [Spence, 2011](https://www.doi.org/10.3758/S13414-010-0073-7): crossmodal links between pitch and elevation, size, and brightness (M3).
- [Plomp and Levelt, 1965](https://www.mpi.nl/publications/item66382/tonal-consonance-and-critical-bandwidth): roughness and critical bandwidth (M5).
- [Krumhansl and Kessler, 1982](https://static1.squarespace.com/static/61509123dbba3159acb3709f/t/615093380580ec0880020ca5/1380667475029/KrumhanslKessler1982TracingPerceviedTonalOrg-SpatialRep-Keys.pdf): key profiles for harmonic distance (M5).
