# Light sequencing theory: stage 1 axioms

Dec 15, 2026 · Revision 3

## Purpose and scope

This theory predicts which light sequencing choices will feel right for a given song on a given display. Stage 1 states 20 axioms. Each one carries a formula, its free parameters, a calibration test, and a result that would disprove it.

The theory has four parts:

- **Musical demand.** What the song asks for. It is read as layers (parts that play for a stretch) and events (single moments), each with a measured importance.
- **Prop capacity.** What each prop can deliver, measured from the viewer's eye.
- **Casting.** A cost function that scores how well a prop fits a layer.
- **Tracking.** A cost function that scores how well the whole display follows the music over time.

Casting answers "which prop". Tracking answers "when, and how much". A sequence is scored by the sum of the two.

Starting values are published figures where research exists and stated guesses where it does not.

The theory is built to need very little from the person using it. They supply a layout, a song, and one real distance. Everything about the display is computed from those. The perception constants and the taste weights ship as defaults, fitted once by the maintainers and published with the theory.

Like music theory, this gives constraints and defaults, not taste. It explains why a choice fails more reliably than it says what to create.

Stage 1 covers no software. The prop model, the music analysis, and the matching engine belong to stages 2 to 4.

The theory formalizes the working rules in `sequencing-playbook.md`. Where an axiom restates a playbook rule, the playbook layer (L0 to L8) is named beside it.

## Vocabulary and units

Every prop quantity is computed for one reference viewing position, as angles and light at the eye. Feet and pixel counts are inputs, not descriptors. No light meter is needed.

### Prop quantities

| Quantity | Symbol | Definition | Unit |
| --- | --- | --- | --- |
| Angular size | θ | 2 × atan(s / 2d), for largest dimension s at distance d | degrees |
| Distance | d | Reference position to the prop's center, from the layout and one real distance that sets its scale | feet |
| Relative luminance | Y | Brightness of a color at a drive level, after gamma (axiom P1) | 0 to 1 |
| Illuminance at the eye | E | Computed: lit pixel count × Y × the controller's brightness limit ÷ d² | relative |
| Perceived weight | Ψ | E raised to the power β (axiom P1). Ψ max is its value at full white with every pixel lit | relative |
| Display share | Ω | The prop's Ψ max divided by the sum of Ψ max over all props | 0 to 1, sums to 1 |
| Weight rank | Ψ̂ | The prop's rank by Ψ max, 0 for the lightest prop and 1 for the heaviest | 0 to 1 |
| Headroom | H | The share of the display the prop can move, across the channels of the display state (axiom O1) | 0 to 1 |
| Angular pixel density | ρ | Pixel count along the main axis divided by θ | pixels per degree |
| Elevation angle | φ | atan((h − eye height) / d), for prop center height h | degrees |
| Eccentricity | ε | Angle between the prop and the center of the display | degrees |

A group of props acts as one prop. Illuminance adds, so E for a group is the sum of its members, and so is Ω.

Only relative illuminance matters, because display share is a ratio. The calculation treats every pixel as an equal point source. Pixel types that differ in output need a per-type factor, which starts at 1.

### Display state

A prop's state at any moment has four channels. Each is scaled 0 to 1.

| Channel | Symbol | Definition |
| --- | --- | --- |
| Level | x₁ | Perceived brightness of the pixels that are lit: their mean Y raised to the power β |
| Color | x₂ | Distance of the current color from the song's home color, in hue and saturation |
| Motion | x₃ | Angular speed of the pattern across the prop, divided by the fastest speed that still reads as motion on that prop (axiom P3) |
| Lit area | x₄ | Share of the prop's pixels that are on |

Level and lit area are independent by construction. Level describes how bright the lit pixels are. Lit area describes how many are lit. Lighting more pixels at the same drive level moves x₄ and leaves x₁ alone.

Intensity can be carried by any channel. A dark yard turning blue is a move in level and color. A sudden static swell after busy motion is a move in motion and level.

### Musical quantities

The song is read as layers and events (axioms L1 to L3). A stem from a source separator is evidence for a layer. It is not a layer.

| Quantity | Symbol | Definition | Range |
| --- | --- | --- | --- |
| Energy | e(t) | Perceived loudness of the layer over time | 0 to 1 |
| Relative level | ℓ | The layer's loudness relative to its own loud level (its 95th percentile while audible) | 0 to 1 |
| Register | r | Spectral centroid on a log frequency scale | 0 (low) to 1 (high) |
| Rate | ν | Onsets per second | Hz |
| Sustain | u | 0 for percussive hits, 1 for held sounds | 0 to 1 |
| Metrical level | m | Subdivision, beat, bar, phrase, or section | 1 to 5 |
| Prominence | π | The layer's share of the listener's attention in a section (axiom L2) | 0 to 1, sums to 1 |
| Event importance | I | How much a single moment stands out (axiom L3) | 0 to 1 |
| Tension | T(t) | Song-level tension (axiom M5) | 0 to 1 |
| Musical fullness | M(t) | Mean relative level over the layers that are audible (axiom T1) | 0 to 1 |

## Layer and event axioms

These three axioms decide what the music is made of and what matters in it. They formalize playbook layers L4 (repeating parts), L5 (lead line), and L6 (accents and events).

### L1. Layers are parts

**Statement.** A layer is a part of the song that audibly enters and leaves as a unit: a repeating part or the lead line. At most K layers are cast at once. Parts beyond that merge into one bed layer.

```latex
\text{cast}(s) = \text{the } K \text{ parts with the highest prominence } \pi \text{ in section } s, \qquad K \le K_{max}
```

Two guitars playing the same figure are one layer. A drum kit is up to three: kick, snare, and hats. A lead and a choir that share one stem are two.

K is also capped by the display. It cannot exceed the number of prop families that can be told apart.

After the layers are chosen, subtract them from the full mix. Any strong energy that remains is a missed layer or a missed event, and is examined before casting.

**Free parameters.** K max, start 3. Listeners count concurrent voices correctly only up to three when the timbres are alike. Distinct timbres raise the limit somewhat, so 4 is the first alternative to test.

**Calibration.** Render one dense passage with 2, 3, 4, and 5 layers cast separately. Pick the version where each part can still be followed.

**Falsified if.** Versions with 5 or more separately cast layers are preferred as often as versions with 3.

### L2. Prominence

**Statement.** In each section, a layer's prominence is its relative level, raised when the part is new and when it is melodic. The lead line is the layer with the highest prominence.

```latex
\pi_L = \frac{\ell_L\,(1 + b_1\,n_L + b_2\,\mu_L)}{\sum_{L'} \ell_{L'}\,(1 + b_1\,n_{L'} + b_2\,\mu_{L'})}
```

n is 1 when the part first enters in this section and falls toward 0 as the section repeats. μ is how melodic the part is, from 0 for unpitched to 1 for a clear single line.

Prominence is per section, not per song. A drum roll that is the whole of a section has the highest prominence there, and is cast as the lead for that section.

**Free parameters.** b₁ and b₂, start 1 each (guess).

**Calibration.** For every section of three songs, name the part the ear follows. Fit b₁ and b₂ so the highest-prominence layer matches the named part.

**Falsified if.** The highest-prominence layer matches the named part in fewer than 70% of sections.

### L3. Events

**Statement.** An event is a single moment that differs sharply from its surroundings. Its importance is the product of its isolation, its rarity, and its structural position. Events are found in the full mix. Stems only say what the event is.

```latex
I = \underbrace{\frac{e_{event}}{e_{mix}}}_{\text{isolation}} \cdot \underbrace{\frac{\log p}{\log p_{min}}}_{\text{rarity}} \cdot \underbrace{\frac{m}{5}}_{\text{position}}
```

Isolation is the event's energy as a share of everything sounding in a window W around it. p is how often its kind of sound occurs in the song, and p min is the rarest kind, so rarity runs from near 0 for a hi-hat to 1 for a sound that occurs once. m is the highest metrical level the event lands on.

The share of the display that answers an event equals its importance. An event with I near 0.05 gets one small prop. An event with I near 1 gets the whole yard. This reproduces the playbook's four response sizes without thresholds.

A lone cymbal crash on the final downbeat has isolation near 1, rarity 1, and position 1. It scores near 1 whichever stem it sits in.

An event kind that recurs gets the same response each time (axiom T3).

**Free parameters.** W, the isolation window. Start one bar (guess).

**Calibration.** Listen to three songs and tap a key at every moment that matters. Rank the model's events by importance and compare the top of the list with the taps.

**Falsified if.** With as many model events as taps, fewer than 70% of the taps are matched.

## Perception axioms

These four axioms describe how the eye responds to light, independent of any music.

### P1. Brightness compression

**Statement.** Perceived brightness grows as a power of light output, with an exponent below 1.

```latex
\Psi = E^{\beta}, \qquad \text{output} = \left(\frac{v}{255}\right)^{\gamma}
```

```latex
Y = 0.2126\,R + 0.7152\,G + 0.0722\,B, \qquad E = \frac{N_{lit} \cdot Y \cdot b}{d^{2}}
```

R, G, and B are the output of each color channel after gamma. N lit is the count of lit pixels, b is the controller's brightness limit from 0 to 1, and d is the distance to the viewer. Equal drive levels therefore do not count as equally bright: full blue carries about a tenth of the weight of full green.

Two exponents are in use, for two different jobs:

- **Across props.** Perceived weight, display share, and weight rank compare one prop with another. They use a single exponent for every prop, so all props sit on one scale.
- **Within a prop.** The level channel x₁ describes a fade on one prop. It uses the exponent that fits that prop's angular size.

**Free parameters.** β across props, start 0.5. β within a prop, start 0.33 for props 5 degrees or wider and 0.5 for point-like props. γ, start 2.2, the WLED default. LED strip guides often use 2.8. The three luminance weights are fixed at the published values for standard display primaries. LED primaries differ somewhat, so they are an approximation.

**Calibration.** Show a prop at a fixed level, then adjust it until it looks half as bright. Repeat at several levels. Fit the within-prop β from the ratio of the computed illuminance at the two levels. For the across-prop β, adjust a small prop until it looks as strong as a large one.

**Falsified if.** A linear fade is judged smoother than a gamma-corrected fade.

### P2. Relative intensity

**Statement.** The impact of a lighting event depends on how far the display state moves from its recent baseline, not on its absolute level. This holds in every channel: level, color, motion, and lit area.

```latex
A(t) = \sqrt{\sum_{j=1}^{4} \alpha_j \left(x_j(t) - B_j(t)\right)^2}, \qquad \tau_j \frac{dB_j}{dt} = x_j(t) - B_j(t)
```

Each channel keeps its own baseline. A move away from the baseline has impact in either direction, so stopping the motion after a busy passage counts as much as starting it after a still one.

**Free parameters.** τ₁ to τ₄, the baseline time constant for each channel. Start 2 seconds each (guess). They are held equal until a channel test separates them. Published adaptation components for brightness run from under 0.1 seconds to about 20 seconds, so only the test can set them. α₁ to α₄, the channel weights. Start 1 each, and held at 1 until a channel test separates them.

**Calibration.** Render the same chorus hit after dims lasting 0, 0.5, 1, and 2 beats. Rate the impact of each. Fit τ to the ratings. Repeat with a color hold before a color change, and with stillness before a burst of motion, to test whether the channels need separate values. Fit the channel weights from paired comparisons of hits that move one channel each.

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

A pulse is the impact of one repetition, from P2, so a repeated change in color, motion, or lit area counts as well as one in level.

**Free parameters.** κ, start 0. Studies disagree on whether flicker sensitivity rises or falls away from the center of view, so the test sets its sign. S max, the comfort limit. It has no starting value. The first calibration sets its default.

**Calibration.** Pulse a prop on the beat. Raise the pulse depth until it becomes distracting, then lower it until it is not. Repeat at two tempos, on a central prop and a peripheral prop.

**Falsified if.** The tolerable pulse depth is the same for light props and heavy props.

## Mapping axioms

These five axioms translate musical structure into time, motion, position, color, and contrast.

### M1. Metrical hierarchy

**Statement.** Lighting changes land on the metrical grid, and bigger changes belong to higher metrical levels.

```latex
t_k = t_0 + \frac{60\,k}{\text{BPM}\cdot q}, \qquad A_{m+1} = \lambda\,A_{m}
```

Here q is subdivisions per beat. A is impact from P2, so the rule covers every channel. m runs through five levels: subdivision, beat, bar, phrase, and section. A phrase is usually 4 or 8 bars.

The same hierarchy applies to props (playbook principle 2). Light props suit low metrical levels and heavy props suit high ones. The mismatch between a layer and a prop is:

```latex
C_{met} = \left\lvert \frac{m - 1}{4} - \hat{\Psi} \right\rvert
```

A kick on the beat (m = 2) fits a prop a quarter of the way up the weight ranking. A lead line that moves by the phrase (m = 4) fits a prop three quarters of the way up. A section-long bed (m = 5) fits the heaviest.

**Free parameters.** λ, the size ratio between adjacent levels. Start 2.

**Calibration.** Paired comparisons of one passage rendered with λ at 1, 2, and 4.

**Falsified if.** λ = 1 is preferred as often as the larger values.

### M2. Tempo-locked motion

**Statement.** Motion looks musical when a pattern crosses its prop in a whole number of beats.

```latex
\text{level}(x,t) = f\!\left(t - \frac{x}{v}\right), \qquad v = \frac{L \cdot \text{BPM}}{60\,n}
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

**Statement.** Distance from the home color tracks the harmonic distance of the current key area from the home key, and stays inside the song's palette. This is the most speculative axiom.

```latex
j = \operatorname{round}\!\left((K_c - 1)\cdot\frac{\lvert k \rvert}{k_{song}}\right), \qquad \text{color} = c_j
```

The palette is an ordered list of K c colors, from the home color c₀ to the most distant color. k counts steps around the circle of fifths from the home key to the key area now in force. k song is the largest value of |k| that occurs in this song, so the farthest key the song visits always reaches the far end of the palette. A song that never leaves its home key has k song = 0 and stays on c₀ under this rule.

k is read from key areas, not from single chords. A key area lasts at least a phrase. Color therefore changes at phrase or section boundaries and never chord by chord, which keeps the playbook rule that color belongs to the song's world.

This axiom covers only the harmonic reason for a color change. The palette itself, and the color given to each recurring section type, remain artistic choices.

**Free parameters.** The palette and its order, an artistic choice per song.

**Calibration.** Paired comparisons of one passage with a key change: harmony-driven palette steps against random palette steps at the same moments.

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

These five axioms decide which prop carries which layer. They are where demand meets capacity.

### O1. Capacity covers demand

**Statement.** A layer can only be carried by a prop or group whose headroom covers the layer's demand. Headroom is the prop's share of the display, spent through whichever channels the prop has.

```latex
C_{cap} = \max\left(0,\; g\,\pi\,\Delta e - H\right), \qquad H = \Omega \cdot \frac{\sum_j \alpha_j c_j}{\sum_j \alpha_j}
```

Demand is the layer's energy swing Δe scaled by its prominence π. A full swing in the lead asks for a large share of the display. The same swing in a minor part asks for little.

c is the prop's capability in each channel:

- **Level.** The usable range of x₁, from the dimmest usable level to full.
- **Color.** 1 for a full-color prop, 0 for a single-color prop.
- **Motion.** 1 when the prop has enough steps to show motion (axiom O3), 0 otherwise.
- **Lit area.** 1 minus 1 over the pixel count. A single flood has none.

Channels are ways to spend a prop's share of the display. They are not substitutes for it. A small prop has a small Ω, so it cannot carry a crescendo alone however many channels it has. Grouping small props adds their shares. Among props of equal share, the one with more channels has more headroom.

**Free parameters.** Gain g, start 1. The channel weights α come from P2.

**Calibration.** Render one crescendo on groups of increasing display share. Find where it stops reading as a crescendo. Repeat with the crescendo carried by motion alone and by lit area alone.

**Falsified if.** A crescendo on a low-share prop is rated equal to one on a high-share group. Or a crescendo carried only by motion or lit area never reads as a crescendo.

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

### O4. Cast share follows prominence

**Statement.** The share of the display given to a layer matches the layer's share of the listener's attention (playbook L2: the dominant part gets the most visible props).

```latex
C_{prom} = \left\lvert \pi_L - \Omega_{cast(L)} \right\rvert
```

Ω cast is the summed display share of every prop the layer is cast on. The term works in both directions. A lead on a tiny prop is under-cast. A minor part on the megatree is over-cast.

Because prominence is per section, casting is per section. A part can hold the largest props in one section and small ones in the next.

**Free parameters.** None new.

**Calibration.** Paired comparisons of one section with the lead and a minor part swapped between a large and a small prop.

**Falsified if.** Swapped casts are preferred as often as matched casts.

### O5. Casting cost

**Statement.** The best assignment of layers to props minimizes the weighted sum of all mismatch terms.

```latex
\text{Cost}_{cast}(L,p) = w_1 C_{cap} + w_2 C_{sal} + w_3 D_{reg} + w_4 C_{met} + w_5 C_{voc} + w_6 C_{prom}
```

Two sets of terms are known to overlap:

- **"Big props move slowly."** C sal, C met, and the size half of D reg all encode it.
- **"Important parts need big props."** C cap and C prom both encode it.

Overlapping terms cannot be given stable separate weights. Before fitting, measure how strongly the terms move together on the comparison set, and fit only one term from any set that moves as one. The others are kept as explanations, not as fitted terms.

**Free parameters.** Six weights, start 1 each.

**Calibration.** Paired comparisons of 10-second clips, fitted by logistic regression. Budget about 15 comparisons for each weight that is fitted.

**Falsified if.** On a held-out song, the model agrees with the viewer's picks less than 70% of the time. Chance is 50%.

## Tracking axioms

These three axioms score the display over time. They formalize the playbook's core principle and its first corollary: the lights are as full as the music at every time scale, and every visual change has a musical change under it. All three can be computed from a rendered sequence and the audio, with no knowledge of how the sequence was built.

### T1. Fullness tracking

**Statement.** Visual fullness follows musical fullness at every time scale.

```latex
M(t) = \operatorname{mean}_{L}\; \ell_L(t), \qquad V(t) = \sum_{p} \Omega_p \cdot \frac{\sum_j \alpha_j\,x_{j,p}(t)}{\sum_j \alpha_j}
```

```latex
C_{track} = 1 - \frac{1}{3}\sum_{s \in \{\text{bar},\,\text{phrase},\,\text{section}\}} \operatorname{corr}\!\left(M_s, V_s\right)
```

M s and V s are the two curves averaged over windows of one bar, one phrase, and one section.

The playbook allows three departures: anticipation, holding back, and meaning over loudness. Each must be written in the plan. The windows they cover are left out of the correlation.

**Free parameters.** None new.

**Calibration.** Compute C track for pairs of versions of the same song where one was rejected and the next approved.

**Falsified if.** Approved versions track no better than the versions they replaced.

### T2. No unexplained change

**Statement.** Every visual change needs a musical change under it. The share of visual impact with no musical impact beneath it should be near zero.

```latex
C_{unexp} = \frac{\sum_k \Omega_k \cdot \max\left(0,\; A^{v}_k - A^{m}_k\right)}{\sum_k \Omega_k \cdot A^{v}_k}
```

k runs over the visual changes in the sequence. A v is the visual impact of change k from P2, and Ω k is the display share of the props that changed. A m is the musical impact at the same moment: the move of musical fullness and onset strength away from their own recent baselines, measured within the sync tolerance of M2.

The term is one-sided on purpose. A musical change with no visual answer is already counted by T1.

**Free parameters.** None new.

**Calibration.** Compute C unexp for the same version pairs as T1. Then inspect the passages a viewer called "too busy" and check that they score high.

**Falsified if.** Passages called "too busy" score no higher than passages that drew no complaint.

### T3. Returns

**Statement.** When material returns, the look returns. The look changes only as much as the music changed (playbook L8).

```latex
C_{ret} = \operatorname{mean}_{(a,b)}\; \left\lvert D_v(a,b) - D_m(a,b) \right\rvert
```

The pairs (a, b) are passages the music analysis marks as the same material. D m is how different the two passages sound, from 0 for identical to 1 for unrelated. D v is how different they look, as the mean gap between their display-state curves after the two passages are aligned in time.

An unchanged return has D m near 0, so it must look the same. A lifted final chorus has a larger D m, so it earns a visible change of the same size.

**Free parameters.** None new.

**Calibration.** Paired comparisons of a second chorus that repeats the first chorus's look against one designed from scratch.

**Falsified if.** The redesigned return is preferred as often as the repeated one.

### Sequence cost

A whole sequence is scored by its casting cost plus its tracking cost:

```latex
\text{Cost}_{seq} = \sum_{(L,p)} \text{Cost}_{cast}(L,p) + w_7 C_{track} + w_8 C_{unexp} + w_9 C_{ret}
```

```latex
P(A \succ B) = \frac{1}{1 + e^{-(\text{Cost}_B - \text{Cost}_A)}}
```

The choice model applies to whole sequences as well as to single casting choices. That is what lets a rejected version and its approved successor serve as a paired comparison.

## Parameter summary

The table lists 41 parameters. They are not fitted together. Seven are fixed at published values and one is an artistic choice per song. The four channel weights are held at 1, and the four time constants are tied and fitted as one, until a test separates them. That leaves 26 values to fit, in five small blocks, each from its own data.

| Symbol | Axiom | Meaning | Start | Basis | Method |
| --- | --- | --- | --- | --- | --- |
| K max | L1 | Most layers cast at once | 3 | Published | Fixed. Test 4 as the alternative |
| b₁, b₂ | L2 | Prominence boosts for new and melodic parts | 1 each | Guess | Section naming |
| W | L3 | Isolation window for events | 1 bar | Guess | Tap test |
| β across props | P1 | Brightness exponent for comparing props | 0.5 | Published range, choice within it a guess | Cross-prop matching |
| β within a prop | P1 | Brightness exponent for fades | 0.33 for props 5 degrees or wider, 0.5 for point-like props | Published | Fixed. Half-brightness matching as a check |
| γ | P1 | Output gamma | 2.2 | WLED default | Fixed. Fade smoothness as a check |
| τ₁ to τ₄ | P2 | Baseline time constant for each channel | 2 s each, tied | Guess, no direct research | Rated impact after dims, holds, and stillness |
| α₁ to α₄ | P2, O1, T1 | Channel weights | 1 each, held | Guess | Paired comparisons, only if a channel test calls for it |
| Δt min | P3 | Fastest step that reads as motion | 30 ms | Published, two-flash | Fixed. Staircase as a check |
| Δt max | P3 | Slowest step that reads as motion | 200 ms | Published, two-flash | Fixed. Staircase as a check |
| κ | P4 | Field position effect on salience | 0 | Research unsettled | Staircase at two positions |
| S max | P4, O2 | Salience comfort limit | None | Set by first calibration | Staircase |
| λ | M1 | Impact ratio between metrical levels | 2 | Guess | Paired comparisons |
| δ lag | M2 | Tolerance when light lags sound | 45 ms | Published, broadcast | Fixed. Staircase as a check |
| δ lead | M2 | Tolerance when light leads sound | 125 ms | Published, broadcast | Fixed. Staircase as a check |
| w φ, w θ | M3 | Elevation and size weights | 1 each | Direction published, size a guess | Logistic regression |
| Palette | M4 | Ordered colors, home color first | Per song | Artistic choice | None |
| a₁ to a₄ | M5 | Tension curve weights | 0.25 each | Guess | Linear regression |
| g | O1 | Demand gain | 1 | Guess | Paired comparisons |
| ρ s | O3 | Surface density threshold | 2 pixels per degree | Guess | Readability test |
| n min | O3 | Minimum motion steps | 8 | Guess | Readability test |
| w₁ to w₆ | O5 | Casting cost weights | 1 each | Guess | Logistic regression on clips |
| w₇ to w₉ | Sequence cost | Tracking cost weights | 1 each | Guess | Logistic regression on version pairs |

The five fitting blocks, with what each fits:

1. **Perception.** τ, κ, S max, the across-prop β, ρ s, and n min, from staircases and matching.
2. **Tension.** a₁ to a₄, from slider ratings.
3. **Importance.** b₁, b₂, and W, from section naming and the tap test.
4. **Casting.** λ, g, w φ, w θ, and w₁ to w₆, from paired clips, after overlapping terms are reduced.
5. **Tracking.** w₇ to w₉, from version pairs.

## Who supplies what

The inputs fall into three groups, and only the first involves the person using the theory.

- **Supplied by the user.** The xLights layout, the song, a palette, and one real distance that sets the layout's scale, such as from the house to the street.
- **Computed per display.** Every prop quantity: distance, angular size, elevation, eccentricity, pixel density, illuminance, perceived weight, display share, and headroom.
- **Shipped as defaults.** The perception constants and the fitted weights in the parameter summary.

## Calibration protocol

The maintainers run calibration once to produce the shipped defaults. Users do not run it. It has ten steps, from the computed prop model to a pass or fail test on an unseen song.

The first source of fitting data is existing work: version histories of finished sequences, where an earlier version was rejected and a later one approved. Each such pair is a paired comparison that costs no new effort. Versions differ in many things at once, so these pairs can fit the tracking weights, which score a whole render. They cannot fit the casting weights, which need pairs that differ in one choice.

1. **Fix the reference position.** Pick the spot where most viewers stand or park, and record one real distance from it.
2. **Compute each prop's light.** From the layout, derive each prop's distance. Compute its illuminance from pixel count, color, controller brightness limit, and distance (axiom P1).
3. **Compute the descriptors.** Derive angular size, perceived weight, display share, headroom, pixel density, elevation, and eccentricity for every prop and group.
4. **Run the perception tests.** Staircases for κ and the salience limit. Cross-prop matching for the across-prop β. The dim, hold, and stillness test for τ. Spot checks on the fixed constants.
5. **Rate tension.** Track felt tension with a slider on three songs, lights off. Fit the four tension weights.
6. **Mark importance.** On the same three songs, name the part the ear follows in each section, and tap every moment that matters. Fit the prominence boosts and check the event ranking.
7. **Score the version pairs.** Compute the three tracking terms for every rejected and approved pair. Fit the tracking weights.
8. **Run paired comparisons.** Render pairs of 10-second clips across the three songs. Each pair differs in one casting choice. Pick the better clip.
9. **Reduce, fit, and prune.** Measure which casting terms move together and keep one from each set. Fit the remaining weights by logistic regression. Cut any term whose weight lands near zero.
10. **Test on a held-out song.** Predict at least 40 new pairs on a fourth song. The theory passes at 70% agreement or better. With only 20 pairs, 70% is too close to what chance can produce.

A failed test is useful. The pairs the model gets wrong show which axiom is missing or mis-weighted.

## Open questions and next stages

Eight gaps remain in stage 1, and the first one blocks realistic starting values.

- **Reference viewing position.** One real distance from the viewing spot is not yet recorded. It sets the scale of the whole prop model.
- **Viewer spread.** Viewers in cars and on foot see different angles. The plan is to compute at the reference position, then check the nearest and farthest spots.
- **Hue and brightness.** P1 weights colors by luminance. Saturated colors also look brighter than their luminance predicts, and that is not yet modeled.
- **Prop interactions.** A bright prop beside a dim one changes how the dim one reads. No axiom covers this yet.
- **The arc.** The playbook reserves something for the peak that no other section gets (L1). T1 rewards matching the music section by section, but nothing yet rewards holding a look back.
- **Texture and palette rules.** "Large props must never look solid" and "one colour scheme across the yard" are playbook rules with measurements in the review scripts. They are not yet axioms.
- **Identity.** The playbook's L0 (imagery, signature looks, lyrics) is outside the theory. It stays a human or planning decision.
- **One viewer.** The first defaults are fitted to one person's judgments. Other viewers may weigh the terms differently, so later fits should pool more people.

The remaining stages build on these axioms:

1. **Stage 2, prop model.** Compute the prop descriptors from the xLights layout and one real distance.
2. **Stage 3, music model.** Extract beats, sections, layers, prominence, events, returns, and the tension curve from audio.
3. **Stage 4, matching rules.** Implement the casting cost and the tracking cost, and produce layer-to-prop assignments.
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
- [Schoeffler and others, 2013](https://archives.ismir.net/ismir2013/paper/000059.pdf): summary of Huron's finding that listeners count up to three concurrent voices (L1).
- [Siedenburg and others, 2021](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2021.608684/full): voice tracking degrades less with more voices when timbres differ (L1).
