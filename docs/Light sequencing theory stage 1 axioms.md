# Light sequencing theory: stage 1 axioms

Dec 16, 2026 · Revision 9

## Purpose and scope

This theory predicts which light sequencing choices will feel right for a given song on a given display. Stage 1 states 28 axioms. Each one carries a formula, its free parameters, a calibration test, and a result that would disprove it.

The theory has four parts:

- **Musical demand.** What the song asks for. It is read as layers (parts that play for a stretch) and events (single moments), each with a measured importance.
- **Prop capacity.** What each prop can deliver, measured from the viewer's eye.
- **Casting.** A cost function that scores how well a prop fits a layer.
- **Tracking.** A cost function that scores how well the whole display follows the music over time.

Casting answers "which prop". Tracking answers "when, and how much". A sequence is scored by the sum of the two.

No term in this theory is a prohibition. Every cost is graded. A choice that one term charges for can be right when the music calls for it and the rest of the display supports it, and the weights exist to settle exactly that. Where a formula has a limit, the limit marks where a cost begins. It never marks where a choice becomes forbidden.

One principle runs under all of it: **intensity is relative**. In the music and in the lights, a moment is intense because of how far it moves from what came just before, not because of how loud or bright it is. The move can be in any direction and in any channel. A busy passage that suddenly stops and swells is intense. So is a sudden change of color. Axiom P2 is the formula for this principle, and the tracking axioms apply it.

Starting values are published figures where research exists and stated guesses where it does not.

The theory is built to need very little from the person using it. They supply a layout, a song, and one real distance. Any flood or wash light also needs its rated output and the surface it lights, entered once, unless the fixture is in the shipped table of common fixtures. Everything else about the display is computed. The perception constants and the taste weights ship as defaults, fitted once by the maintainers and published with the theory.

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
| Node output | o | Light output of one node relative to one standard pixel. 1 for a standard pixel. For a flood, its rated output divided by a standard pixel's, times the reflectance of the surface it lights | relative |
| Illuminance at the eye | E | Computed: lit node count × o × Y × the controller's brightness limit ÷ d² | relative |
| Perceived weight | Ψ | E raised to the power β (axiom P1). Ψ max is its value at full white with every pixel lit | relative |
| Display share | Ω | The prop's Ψ max divided by the sum of Ψ max over all props | 0 to 1, sums to 1 |
| Weight rank | Ψ̂ | The prop's rank by Ψ max, 0 for the lightest prop and 1 for the heaviest | 0 to 1 |
| Headroom | H | The share of the display the prop can move, across the channels of the display state (axiom O1) | 0 to 1 |
| Angular pixel density | ρ | Pixel count along the main axis divided by θ | pixels per degree |
| Elevation angle | φ | atan((h − eye height) / d), for prop center height h | degrees |
| Eccentricity | ε | Angle between the prop and the center of the display | degrees |

A group of props acts as one prop. Illuminance adds, so E for a group is the sum of its members, and so is Ω.

Only relative illuminance matters, because display share is a ratio.

A node is not always a pixel. A flood is one node in the layout and may put out as much light as dozens of pixels, spread across a wall. Counting nodes alone would give it almost no display share. Two things correct this:

- **Output.** Node output o comes from the fixture's rated output, in lumens where known and in watts otherwise. The standard pixel's own output is an implementation constant, so the ratio is defined. A wash light reaches the eye by reflection, so its output is also multiplied by the reflectance of the lit surface, another constant.
- **Size.** A wash fixture's angular size is the surface it lights, not the fixture. The layout does not record that surface, so it is entered once per fixture.

### Display state

A prop's state at any moment has four channels. Each is scaled 0 to 1.

| Channel | Symbol | Definition |
| --- | --- | --- |
| Level | x₁ | Perceived brightness of the pixels that are lit: their mean Y raised to the power β |
| Color | x₂ | Distance of the current color from the song's home color, in hue and saturation |
| Motion | x₃ | How much is moving: change across the prop's pixels per second that is not explained by a change in level, color, or lit area, divided by the most the prop can show (axiom P3) |
| Lit area | x₄ | Share of the prop's pixels that are on |

Motion measures activity, not its kind. A chase and a sparkle of equal activity score the same. The channel exists so that a start or a stop can be detected, which is all the principle of relative intensity needs.

Level and lit area are independent by construction. Level describes how bright the lit pixels are. Lit area describes how many are lit. Lighting more pixels at the same drive level moves x₄ and leaves x₁ alone.

Intensity can be carried by any channel. A dark yard turning blue is a move in level and color. A sudden static swell after busy motion is a move in motion and level.

### Stacks

A prop is not limited to one layer. It carries a stack: usually a background layer, and at times a highlight layer on top of it.

| Quantity | Symbol | Definition | Range |
| --- | --- | --- | --- |
| Cast fraction | f | The fraction of a prop's headroom that one layer uses on that prop | 0 to 1, sums to at most 1 over the layers on a prop |
| Cast share | Ω cast | A layer's share of the display: the sum over its props of cast fraction × display share | 0 to 1 |

The layer with the largest fraction on a prop is its highlight. The others are its background. The fractions are choices made in casting, not parameters of the theory.

### Musical quantities

The song is read as layers and events (axioms L1 to L3). A stem from a source separator is evidence for a layer. It is not a layer.

| Quantity | Symbol | Definition | Range |
| --- | --- | --- | --- |
| Energy | e(t) | Perceived loudness of the layer over time | 0 to 1 |
| Relative level | ℓ | The layer's loudness relative to its own loud level (its 95th percentile while audible) | 0 to 1 |
| Layer share | s | The layer's share of the song's sound: its loudness-weighted energy at its loud level, divided by the sum over all layers | 0 to 1, sums to 1 |
| Register | r | Spectral centroid on a log frequency scale | 0 (low) to 1 (high) |
| Rate | ν | Onsets per second | Hz |
| Sustain | u | 0 for percussive hits, 1 for held sounds | 0 to 1 |
| Metrical level | m | Subdivision, beat, bar, phrase, or section | 1 to 5 |
| Prominence | π | The layer's share of the listener's attention in a section (axiom L2) | 0 to 1, sums to 1 |
| Event importance | I | How much a single moment stands out (axiom L3) | 0 to 1 |
| Tension | T(t) | Song-level tension (axiom M5) | 0 to 1 |
| Musical fullness | M(t) | The relative level of every layer in the song, weighted by layer share and summed. A layer that is silent at that moment counts as 0 (axiom T1) | 0 to 1 |

### Musical state

The music has a state too, with four channels that mirror the display state. Intensity in the music is a move in any of them.

| Channel | Symbol | Definition |
| --- | --- | --- |
| Level | y₁ | Musical fullness M |
| Activity | y₂ | Onsets per second across the mix, divided by a fixed reference rate and capped at 1 |
| Timbre | y₃ | Which sounds are playing: the spectral shape of the mix. A change of lead moves this channel even when loudness does not change |
| Harmony | y₄ | The key and chord content, as a pitch-class profile |

Level and activity are numbers. Timbre and harmony are profiles, and what matters is how far the current profile is from the recent one. That distance is 1 minus the cosine similarity of the two profiles, which runs from 0 for the same shape to 1 for shapes with nothing in common.

Every channel is on a fixed scale, the same for every song. None is ranked against the song's own range. A quiet song therefore makes smaller moves than a loud one, and axiom T2 decides how much of that difference the lights should follow.

## Layer and event axioms

These three axioms decide what the music is made of and what matters in it. They formalize playbook layers L4 (repeating parts), L5 (lead line), and L6 (accents and events).

### L1. Layers are parts

**Statement.** A layer is a part of the song that audibly enters and leaves as a unit: a repeating part or the lead line. At most K layers are cast at once. Parts beyond that merge into one bed layer, which is cast like any other layer, usually as background across many props.

```latex
\text{cast}(s) = \text{the } K \text{ parts with the highest prominence } \pi \text{ in section } s, \qquad K \le K_{max}
```

Two guitars playing the same figure are one layer. A drum kit is up to three: kick, snare, and hats. A lead and a choir that share one stem are two.

K is also capped by the display. It cannot exceed the number of prop families that can be told apart.

K is a ceiling, not a target. A part that is found and measured need not be cast. In a quiet verse led by a voice, a drum part can be accurate, audible, and still wrong to show. Whether a found part is cast in a section is a choice, and L2 says what it turns on.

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

A lasting change of lead is a section boundary. When vocals give way to a guitar solo, a new section begins, or at least a new variant of the same section. Prominence is therefore computed per phrase first, and the section is split where a new lead takes over and holds for the minimum length.

A lead that changes and changes back inside that length does not split the section. Call and response between two parts makes one section with two leads. Both are cast for the whole section, each on its own props, and each lights when it sounds. No recast is involved.

Leading is not loudness. On the three songs run so far the vocal's layer share was 0.36, 0.44, and 0.50. One of them is carried by its vocal and its harmonies from the first bar, with the drums as support that should not be seen until the choruses. The other two are not. Nothing in those shares, or in the relative levels behind this formula, tells the three apart. Until a measure exists, the part that leads each section is named by a person, or accepted from the formula and corrected after the first build.

A part also has a way of being followed. Some parts are followed by their timing: each hit is answered. Others are followed by their feel: the lights take the part's mood and its rise and fall, and mark only its peaks. A voice in a slow song is the usual case of the second kind. The way is recorded with the cast, and T8 scores each kind differently.

**Free parameters.** b₁ and b₂, start 1 each (guess). The minimum hold for a new lead, start 2 phrases (guess).

**Calibration.** For every section of three songs, name the part the ear follows. Fit b₁ and b₂ so the highest-prominence layer matches the named part.

**Falsified if.** The highest-prominence layer matches the named part in fewer than 70% of sections. Or the boundaries this rule adds fall where a listener hears no change of section. The second run already counts against the first clause: on a song led by its voice, the formula gave no reason to hold the drums back.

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
Y = 0.2126\,R + 0.7152\,G + 0.0722\,B, \qquad E = \frac{N_{lit} \cdot o \cdot Y \cdot b}{d^{2}}
```

R, G, and B are the output of each color channel after gamma. N lit is the count of lit nodes, o is the node output, b is the controller's brightness limit from 0 to 1, and d is the distance to the viewer. Equal drive levels therefore do not count as equally bright: full blue carries about a tenth of the weight of full green.

Two exponents are in use, for two different jobs:

- **Across props.** Perceived weight, display share, and weight rank compare one prop with another. They use a single exponent for every prop, so all props sit on one scale.
- **Within a prop.** The level channel x₁ describes a fade on one prop. It uses the exponent that fits that prop's angular size.

**Free parameters.** β across props, start 0.5. β within a prop, start 0.33 for props 5 degrees or wider and 0.5 for point-like props. γ, start 2.2, the WLED default. LED strip guides often use 2.8. The three luminance weights are fixed at the published values for standard display primaries. LED primaries differ somewhat, so they are an approximation.

**Calibration.** Show a prop at a fixed level, then adjust it until it looks half as bright. Repeat at several levels. Fit the within-prop β from the ratio of the computed illuminance at the two levels. For the across-prop β, adjust a small prop until it looks as strong as a large one.

**Falsified if.** A linear fade is judged smoother than a gamma-corrected fade.

### P2. Relative intensity

**Statement.** Intensity is relative. The impact of a lighting event depends on how far the display state moves from its recent baseline, not on its absolute level. This holds in every channel: level, color, motion, and lit area.

```latex
A(t) = \sqrt{\sum_{j=1}^{4} \alpha_j \left(x_j(t) - B_j(t)\right)^2}, \qquad \tau_j \frac{dB_j}{dt} = x_j(t) - B_j(t)
```

Each channel keeps its own baseline. A move away from the baseline has impact in either direction, so stopping the motion after a busy passage counts as much as starting it after a still one.

The same holds for the music. Musical impact is how far the musical state moves from its own recent baseline, across its four channels, and axiom T2 matches the two.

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

**Free parameters.** κ, start 0. Studies disagree on whether flicker sensitivity rises or falls away from the center of view, so the test sets its sign. S max, the comfort limit. Its provisional value is the highest sustained salience that approved sequences place on any prop. A staircase on the real lights refines it later.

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

Speed follows the feel of the section, not its fastest notes. A slow intro takes slow motion even when quick notes sit inside it. The number of beats per crossing comes from the section's mean tension, and a heavy prop has a floor on how fast it may be crossed:

```latex
n = 2^{\operatorname{round}\left(3\,(1 - \bar{T}_s)\right)}, \qquad \frac{60\,n}{\text{BPM}} \;\ge\; t_{heavy} \cdot \hat{\Psi}
```

The first rule gives 8 beats per crossing in the calmest sections and 1 in the most tense. The second is the comfortable speed. The crossing time should be at least t heavy on the heaviest prop, and that floor relaxes in proportion to weight rank, down to the motion window of P3 on the lightest. When the first rule goes under the floor, the default is to double n until it holds. Faster motion than this is flagged, not ruled out. A short burst on a big moment can earn it.

At 128 BPM a beat lasts 0.47 seconds. In the most tense section the first rule gives n = 1. The heaviest prop then needs n = 2, a crossing of 0.94 seconds. A prop halfway down the ranking may keep n = 1.

**Free parameters.** t heavy, the shortest crossing time on the heaviest prop. Start 0.9 seconds (guess, from one sequencer's report that a mega tree turning faster than about half a rotation per second looks frantic). n is no longer free. It follows from tension and the limit. Sync tolerance δ, start 45 ms when light lags sound and 125 ms when light leads. Both are broadcast detection thresholds.

**Calibration.** Offset a chase from the beat in 10 ms steps until it looks early or late.

**Falsified if.** Chase speeds unrelated to the tempo are rated as equally musical. Or motion matched to the fastest notes of a calm section is preferred to motion matched to its tension. Or the fastest crossing that still looks comfortable is the same on heavy and light props.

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

### M4. Musical distance to color

**Statement.** Distance from the home color tracks how far the current section is, musically, from the song's home section, and stays inside the song's palette. This is the most speculative axiom.

```latex
j = \operatorname{round}\!\left((K_c - 1)\cdot\frac{q_w}{W - 1}\right), \qquad \text{color} = c_j
```

The palette is an ordered list of K c colors, from the home color c₀ to the most distant color. A world is a set of sections that share their material, such as every verse. The home world is the one the song spends the most time in. The song's W worlds are put in order of their musical distance from home, and q is a world's place in that order, from 0 for home to W − 1 for the farthest. The musical distance is the D m that T3 uses: how different two passages sound, from their timbre, harmony, and level.

The order is used, not the raw distance. A chorus and a bridge can sit equally far from the verse and still sound nothing like each other. Placed by raw distance they would share a color. Placed by order they take neighboring colors, as long as the palette has enough of them. With fewer colors than worlds, the worlds nearest each other in the order share a color. The farthest world always takes the far end of the palette. A song with a single world stays on the home color.

A key change is one way to be far from home, and it counts through the harmony part of the distance. A bridge in the home key is another. A song that never changes key still gets palette steps, because its sections still differ.

Color changes only at section boundaries and key-area boundaries, never chord by chord. That keeps the playbook rule that color belongs to the song's world.

The palette is optional. Without one, the default palette in the defaults file is used. It starts as three colors spaced evenly around the hue circle (guess). Choosing a palette for a song, and overriding the color of any section, remain artistic choices.

**Free parameters.** The palette and its order, an artistic choice per song, with a default.

**Calibration.** Paired comparisons of one song: palette steps that follow the order of musical distance, against the same colors given to the same worlds in random order.

**Falsified if.** The random order is preferred as often.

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

These seven axioms decide which prop carries which layer, and what a lit prop must show. They are where demand meets capacity.

### O1. Capacity covers demand

**Statement.** A layer can only be carried by props whose headroom, in the fractions the layer is given, covers the layer's demand. Headroom is the prop's share of the display, spent through whichever channels the prop has.

```latex
C_{cap} = \max\left(0,\; g\,\pi_L\,F^{pk}_s\,\Delta e_L - \sum_p f_{L,p}\,H_p\right), \qquad H_p = \Omega_p \cdot \frac{\sum_j \alpha_j c_j}{\sum_j \alpha_j}
```

The sum runs over the props the layer is cast on, and f is the layer's cast fraction on each. Demand is the layer's energy swing Δe scaled by its prominence π and by F pk, the section's peak musical fullness. The peak is used here, and not the mean that O4 uses, because capacity has to cover the section's largest moment. A full swing in the lead of a full chorus asks for a large share of the display. The same swing in a minor part, or in a lone instrument, asks for little.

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

### O4. Cast share follows prominence and fullness

**Statement.** Fullness sets how much of the display is in use. Prominence sets how that part is divided among the layers (playbook L2: the dominant part gets the most visible props). Props carry stacks, so a layer takes a fraction of each prop it plays on.

```latex
C_{prom} = \left\lvert \pi_L \cdot \bar{F}_s - \sum_p f_{L,p}\,\Omega_p \right\rvert, \qquad \sum_L f_{L,p} \le 1
```

F̄ is the section's mean musical fullness. Prominence sums to 1 over the layers, so the cast shares sum to F̄, not to 1. In a full chorus nearly the whole display is cast. In a sparse verse most of it is left uncast.

The term works in both directions. A lead given a sliver of a small prop is under-cast. A minor part given all of the megatree is over-cast.

A prop is never simply "the vocal prop". Take a megatree whose highlight is the vocal, over a background from the bed. When the vocal gives way to a guitar solo:

- The megatree keeps its background. Its highlight ends, so the megatree recedes without going dark.
- The arches take the guitar as their highlight.
- If the guitar is alone in the song, its prominence is 1 but fullness is low. Fullness is then the guitar's own layer share, perhaps a fifth of the song's sound. The guitar's target is about a fifth of the display, and nothing else is cast.

Because prominence is per section, casting is per section. A part can hold a large fraction of the largest props in one section and a small fraction of small ones in the next.

No separate rule is needed to keep casting stable. A recast is a visual change, and T2 scores it like any other: free where the music changes, costly where it does not. A lasting change of lead is a section boundary (L2) and a large move in timbre, so a handoff always has a musical cause. When material returns, T3 brings its cast back with it.

**Free parameters.** None new. The cast fractions are choices, not parameters.

**Calibration.** Paired comparisons of one section with the lead and a minor part swapped between a large and a small prop. Then a handoff rendered two ways: the old lead's prop dropping to background, against the same prop going fully dark.

**Falsified if.** Swapped casts are preferred as often as matched casts. Or the handoff that goes fully dark while the bed still plays is preferred as often as the one that drops to background. Or a cast that keeps every part on the same props for the whole song is preferred to one recast per section. Some sequencers hold that fixed view, so that the audience learns which prop is which instrument. If the test agrees with them, a persistence term is needed after all.

### O5. Casting cost

**Statement.** The best assignment of layers to props, with their cast fractions, minimizes the weighted sum of all mismatch terms.

```latex
\text{Cost}_{cast}(L,p) = w_1 C_{cap} + w_2 C_{sal} + w_3 D_{reg} + w_4 C_{met} + w_5 C_{voc} + w_6 C_{prom}
```

Two sets of terms are known to overlap:

- **"Big props move slowly."** C sal, C met, and the size half of D reg all encode it.
- **"Important parts need big props."** C cap and C prom both encode it.

Overlapping terms cannot be given stable separate weights. Before fitting, measure how strongly the terms move together on the comparison set, and fit only one term from any set that moves as one. The others are kept as explanations, not as fitted terms.

**Free parameters.** Six weights, start 1 each.

**Calibration.** Paired comparisons of 10-second clips, judged on the xLights preview and fitted by logistic regression. Budget about 15 comparisons for each weight that is fitted.

**Falsified if.** On a held-out song, the model agrees with the viewer's picks less than 70% of the time. Chance is 50%.

### O6. Distinct parts

**Statement.** Parts that sound at the same time should look different from each other. A display that shows fewer looks than the music has parts is spending several voices on one line.

```latex
C_{dist} = \frac{\max\left(0,\; \min(K_s,\,K_{max}) - U_s\right)}{K_{max}}
```

K s is the number of parts worth casting in section s, from L1. U s is the number of distinct looks on the display in that section. Two props share a look when they carry the same layer with the same effect idea, whatever their size or position.

The commonest case is two heavy props doubled. A megatree and a pair of matrices running one shader are one look, however much of the display they cover. That is right when the music is one thing, such as a lone instrument or a full unison hit. It costs when the vocal, the drums, and the bed are all playing and the display shows only two looks for the three of them.

With three parts playing and K max at 3, three looks cost 0, two cost 0.33, and one costs 0.67.

Doubling is not charged for its own sake. A section with one part wants one look, and T5 already asks for large units when the music is full. The cost only begins when a part has no look of its own.

This term is scored per section and added to the sequence cost. It needs a declared cast: the build states which look each prop carries. No measure of "the same look" from a render alone is defined yet.

**Free parameters.** None new. It uses K max from L1.

**Calibration.** Paired comparisons of one full section built two ways: the two heaviest props sharing one look, against the same props carrying two different parts.

**Falsified if.** The doubled version is preferred as often as the split one in sections with three or more parts.

### O7. Texture

**Statement.** A lit prop shows variation across its pixels. A prop held at one even level reads as flat however it is coloured or faded, and flat reads as boring. A plain fill is for a hit.

```latex
C_{flat} = \frac{\sum_p \Omega_p \sum_t \left(1 - I(t)\right)\,\text{flat}_p(t)}{\sum_p \Omega_p \sum_t \text{lit}_p(t)}
```

lit is 1 while a meaningful share of the prop's pixels is on. flat is 1 while the prop is lit and the level of its lit pixels is nearly the same across the prop: their spread, divided by their mean, is under a set threshold. I is the importance of the musical event at that moment, from L3, so a fill on a big hit is discounted and a fill held under a verse is not.

The cost runs from 0, when every lit prop carries a texture, to 1, when the whole display is even fills on unimportant moments.

A slow fade does not make a fill textured. A prop that brightens evenly over a verse is flat at every moment of it. The build belongs on the texture: the same plasma, twinkle, or drifting gradient, with its brightness rising.

Texture has a price in light. At the same drive level a textured prop puts out about half the light of a plain fill, because part of it is dark at any moment. A plan that swaps fills for textures and keeps the brightness numbers halves the display, and it does so unevenly: fills that remain, such as hit accents and approach layers, now stand above everything else. This is the same gap that g full exists to cover in T1.

The opposite fault is the same measurement at the other end. A heavy prop lit on nearly all of its pixels at a near-even level is solid, and a solid megatree is the largest flat thing a display can show. Stacking a shared texture over a prop's own texture pushes it that way: two sparse fields, combined by taking the brighter of the two, cover most of the prop.

This term is intended to be at odds with nothing but habit. "Unless it is a big hit, almost never use a plain fill" was the owner's rule after the second run, with one exception the owner named: where flat is what the passage means.

Measured on four builds of one song: the two built from plain fills with brightness ramps scored 0.64 and 0.52, and their viewer's note was that flat is boring. The two rebuilt with a texture on every prop scored 0.07 and 0.05. The measure here did not yet discount hits, so the last two figures are mostly drum accents.

**Free parameters.** None new. The evenness threshold is an implementation constant.

**Calibration.** One verse built three ways: plain fills with a brightness ramp, the same ramp on a slow texture per prop, and the texture at twice the drive level so the two put out equal light.

**Falsified if.** The plain-fill version is preferred as often as the textured one at equal light. Or the textured version is only preferred when it is also brighter, which would mean the term is measuring light and not texture.

## Tracking axioms

These nine axioms score the display over time. They formalize the playbook's core principle and its first corollary: the lights are as full as the music, and every visual change has a musical change under it. T1 handles the slow shape of the song. T2 handles the moments. T3 handles repeats. T4 and T5 score the display as a whole: whether moving in lockstep is an accent or the whole show, and how the size of its moving units grows over the song. T6 and T7 score the boundaries between sections: how the display arrives, and how it approaches. T8 asks whether each part of the music can be found in the lights. T9 asks whether the display builds toward each peak. All nine can be computed from a rendered sequence and the audio, with no knowledge of how the sequence was built.

### T1. Fullness tracking

**Statement.** Over phrases and sections, how much of the display is lit, and how brightly, follows how full the music is.

```latex
M(t) = \sum_{L} s_L\,\ell_L(t), \qquad V(t) = \sum_{p} \Omega_p \cdot \frac{x_{1,p}(t) + x_{4,p}(t)}{2}
```

```latex
C_{track} = 1 - \frac{1}{2}\sum_{s \in \{\text{phrase},\,\text{section}\}} \rho_c\!\left(g_{full}\,M_s,\; V_s\right), \qquad \rho_c(a,b) = \frac{2\,\operatorname{cov}(a,b)}{\operatorname{var}(a) + \operatorname{var}(b) + (\bar{a} - \bar{b})^2}
```

M s and V s are the two curves averaged over windows of one phrase and one section.

Musical fullness weights each layer by its share of the song's sound. This makes it independent of how finely the analysis divides the song. Splitting one layer into two leaves fullness unchanged while both play, because the two new shares add up to the old one. A plain mean over layers does not have this property: one instrument alone would score a quarter with four layers found and a seventh with seven. The shares use loudness-weighted energy, which adds when parts are combined.

ρ c is the concordance coefficient. Plain correlation only asks whether the two curves rise and fall together, so a display that is uniformly too dim, or lit nearly full all song, would score as well as one that matches. Concordance also penalizes a gap in overall amount and in range.

g full is the visual fullness a display should reach when the music is completely full. It is below 1 because a display that reads as full is rarely a solid fill. A chase or a sparkle that covers a prop lights well under half its pixels. Without the gain, concordance would call every textured look too dim and would score a solid fill as the ideal.

Visual fullness counts level and lit area only. Motion and color are left out on purpose. A passage does not become fuller by moving faster, and a display that stops moving to swell has not emptied. Those moves are intensity, and T2 scores them.

The playbook allows three departures: anticipation, holding back, and meaning over loudness. Each must be written in the plan. The windows they cover are left out of the calculation.

**Free parameters.** g full. Its provisional value is the visual fullness that approved sequences reach in their fullest sections, divided by the musical fullness of those sections.

**Calibration.** Compute C track for labeled pairs of versions of the same song, one rejected and one approved, using only pairs whose rejection was about fullness or pacing.

**Falsified if.** Approved versions track no better than the rejected versions they are paired with. Or plain correlation separates approved from rejected versions better than concordance does, which would mean the absolute amount does not matter to the viewer. Or g full differs widely from one approved sequence to the next, which would mean no single target exists.

### T2. Impact matching

**Statement.** Intensity is relative on both sides, and the two sides match. Every visual change has a musical change under it, every musical change is answered, and the size of one matches the size of the other. Which channel carries the change does not matter, on either side.

```latex
A^{M}(t) = \sqrt{\sum_{j=1}^{4} \mu_j\, d_j(t)^2}, \qquad A^{V}(t) = \frac{1}{A_{max}} \sum_p \Omega_p\,A_p(t)
```

```latex
\hat{A}^{M}(t) = \min\!\left(1,\; \frac{A^{M}(t)}{\sqrt{\textstyle\sum_j \mu_j}\;\cdot P^{\,\eta}}\right), \qquad C_{imp} = \operatorname{mean}_k \left\lvert A^{V}_k - g_{imp}\,\hat{A}^{M}_k \right\rvert
```

d j is how far musical channel j has moved from its own recent baseline: level, activity, timbre, and harmony. A lead handing to another at the same loudness moves level and activity very little and moves timbre a great deal, so the recast that answers it has a musical cause.

A p is the impact of prop p from P2. A max is the largest value the sum can take, so visual impact runs from 0 to 1 as a share of everything the display could do at once. It is not ranked against itself. A display that is uniformly timid, or uniformly frantic, therefore scores badly even when its peaks line up with the music.

The square root of the summed weights is the largest value musical impact can take, so dividing by it puts musical impact on a fixed 0 to 1 scale, the same for every song. P is the 95th percentile of that scaled impact within the song: how big this song's big moments are.

η is the range compensation. It sets how far a quiet song is scaled up toward a loud one:

- **η = 0.** No compensation. A ballad whose biggest moment is a quarter the size of a dance track's gets a quarter of the visual response.
- **η = 1.** Full compensation. Every song's biggest moment gets the same visual response, however small the musical move.
- **In between.** The ballad's climax still reads as its climax, but the display does not hit as hard as it would for the dance track.

With η at 0.5, a song whose big moments measure 0.6 has them scaled to 0.77. A song whose big moments measure 0.15 has them scaled to 0.39, about half as much.

g imp is the share of the display's possible impact that the biggest moment of the most dynamic song should reach.

k runs over the moments where either curve peaks above a set threshold, and the two are compared within the sync tolerance of M2.

The cost has two halves, reported separately:

- **Unexplained.** The lights moved more than the music did. This is the "too busy" half.
- **Missed.** The music moved more than the lights did. This is the "too flat" half.

A busy passage that stops dead and swells on a big musical arrival scores well. The motion channel falls far from its baseline and the level channel rises far from its own, so the visual impact is large at a moment when the musical impact is large.

**Free parameters.** μ₁ to μ₄, the musical channel weights. Start 1 each, and held at 1 until a test separates them. g imp. Its provisional value is the level approved sequences reach at their songs' biggest moments. η, start 0.5 (guess).

**Calibration.** Compute both halves for the same labeled version pairs as T1. Then inspect the passages a viewer called "too busy" and "too flat". For η, take the approved sequences of a quiet song and a loud one and compare the peak visual impact of each with the size of its song's big moments. η is the slope of that relation on a log scale, subtracted from 1.

**Falsified if.** Passages called "too busy" score no higher on the unexplained half than passages that drew no complaint. Or passages called "too flat" score no higher on the missed half. For η: if approved sequences of quiet and loud songs peak at the same visual impact, η is 1 and the fixed scale adds nothing. If their peaks are in proportion to the music, η is 0.

### T3. Returns

**Statement.** When material returns, the look returns, a little deeper. The look changes as much as the music changed, plus a small lift for the repeat (playbook L8).

```latex
C_{ret} = \operatorname{mean}_{(a,b)}\; \left\lvert D_v(a,b) - \min\!\left(1,\; D_m(a,b) + h\right) \right\rvert
```

The pairs (a, b) are passages the music analysis marks as the same material, where a is the most recent earlier occurrence of b. D m is how different the two passages sound, from 0 for identical to 1 for unrelated. D v is how different they look, as the mean gap between their display-state curves after the two passages are aligned in time.

h is the lift. It follows from the first principle. Intensity is relative, so a look repeated exactly has less impact the second time. A return should echo the earlier look and add to it: more of the display, another layer, a stronger version of the same idea. It should not switch to a different idea. This also covers the two halves of one chorus, where the second half continues and deepens the first.

An unchanged return has D m near 0, so it should look the same apart from the lift. A lifted final chorus has a larger D m, so it earns a visible change of that size and the lift on top.

With h at 0.1 and a return that sounds almost the same (D m = 0.05), an exact copy costs 0.13, a deepened return costs 0, and a redesign from scratch costs 0.55.

**Free parameters.** h, start 0.1 (guess). At 0 the rule is "an unchanged return looks the same".

**Calibration.** Comparisons of a second chorus built three ways: an exact copy of the first chorus's look, the same look deepened, and one designed from scratch.

**Falsified if.** The redesigned return is preferred as often as the repeated one. For h: if the exact copy is preferred as often as the deepened return, h is 0.

### T4. Lockstep as accent

**Statement.** The whole display moving as one works as an accent on top of other things. It fails when it is all the display does. The cost is the share of the display's visual impact that comes from lockstep moments, with important moments discounted.

```latex
\Lambda = \frac{\sum_{k \in \text{lock}} (1 - I_k)\, A^{V}_k}{\sum_t A^{V}(t)}, \qquad C_{lock} = \operatorname{mean}_{\text{phrases}}\; \Lambda
```

A lockstep moment is one where a large share of the display pulses together, within the sync tolerance of M2. The sum on top runs over those moments in a phrase. The sum underneath runs over all of the phrase. I is the importance of the musical event at that moment, from L3. Λ runs from 0, when nothing moves in lockstep, to 1, when lockstep pulses on unimportant beats are everything the display does.

There is no ceiling on how much of the display may flash together. A whole-house flash is not a fault in itself. What matters is what else is going on:

- **Every zone pulsing on every beat, and nothing else.** All of the visual impact is lockstep, and the beats are unimportant. Λ is near 1. This is the plainest sign of a sequence that was generated and not designed.
- **A whole-house flash as an accent over layers.** The flash lands on a figure in the music, a couple of times a bar. Between the flashes the props carry their own motion over a bed that never goes dark. Most of the visual impact is not lockstep, so Λ is low.
- **One full-display hit on the song's biggest moment.** Its importance is near 1, so it is discounted almost entirely.

Lockstep is about pulses. A slow texture shared by the whole display is something else, and this term does not charge for it. One picture drifting across every prop for minutes at a time contains no moment where the display rises together. In the second run the owner used exactly that as the main carrier of the build: a whole-display layer combined with the props' own looks, entering at the first peak and thickening as the song filled. What it changes is the grouping scale of T5, which goes to 1 while it plays, and that is where the theory should look for it.

Measured on one real passage that its owner counts as a success: a whole-house flash twice a bar, over video and expanding-ring layers. About 90% of the pixels rise together at each hit. Even so, the lockstep moments take up about a fifth of the time and about two fifths of the visual change. The measure was crude and probably reads low. It is the first number in this document that comes from a real render.

Axiom O2 cannot see this, because O2 scores one prop at a time. T2 covers a different question: whether each flash has a musical cause. A flash can be fully explained by the music and still be the only thing happening.

**Free parameters.** None new. The share of the display that makes a moment count as lockstep is an implementation constant.

**Calibration.** Three builds of one passage: every prop pulsing on the beat with nothing else, the same pulse as an accent over independent layers, and the layers alone.

**Falsified if.** The version with only the pulse is preferred as often as the accented one. Or approved passages score as high on Λ as passages rejected for being too busy.

### T5. Arc

**Statement.** The units that move together are small when the music is sparse and large when it is full. Single props carry a verse. Large groups carry a chorus (playbook L1).

```latex
G_s = \sum_u \Omega_u^{\,2}, \qquad C_{arc} = 1 - \operatorname{corr}_{rank}\!\left(G_s,\; \bar{F}_s\right)
```

A unit is a set of props whose level and lit area rise and fall together through the section. Ω u is the display share of unit u. G is the grouping scale. It is near 0 when the display is many small independent units and 1 when the whole display moves as one. The correlation runs over the song's sections, by rank.

Ten props of equal share moving independently give G = 0.1. Two groups of half the display each give 0.5. The whole display as one unit gives 1.

The second half of the arc, depth late, needs no separate term. The lift in T3 already asks each return to add to the one before, so depth accumulates through the song.

This axiom is among the more speculative. It rests on the playbook's rule and one other sequencer's report.

**Free parameters.** None new. The threshold for "rise and fall together" is an implementation constant.

**Calibration.** Paired comparisons of one song built two ways: grouping that grows with fullness, against the same looks with the grouping reversed, large groups in the verses and single props in the choruses.

**Falsified if.** The reversed version is preferred as often.

### T6. Arrivals

**Statement.** At a section boundary the display changes state as sharply as the music does. A big musical arrival is met by a visible change of look that lands on the boundary, not one smeared across it.

```latex
C_{arr} = \frac{\sum_b J_b \cdot \max\!\left(0,\; 1 - \dfrac{J^{V}_b}{g_{arr}\,J_b}\right)}{\sum_b J_b}
```

b runs over the section boundaries. J b is the musical jump: how far the musical state moves between the bar before the boundary and the bar after it, over the four musical channels, on the same fixed scale as T2. J V is the visual jump: how far the display state moves between the beat before the boundary and the beat after it, over the four display channels, weighted by display share.

The two windows differ on purpose. The music is measured over a bar each side, so the term knows how large the change of section is. The lights are measured over a beat each side, so only change that lands on the boundary counts. A crossfade that takes two bars moves the display just as far in the end and scores almost nothing here.

Each boundary is weighted by its musical jump. A boundary where little changes in the music asks for little, and a soft handover there costs nothing.

The term is one-sided. It charges for an arrival the lights did not make. A change of look larger than the music called for is already charged by the unexplained half of T2.

The direction of the jump does not matter. A hard stop into a breakdown is an arrival as much as a chorus is. The display going from full to nearly dark on the boundary scores as well as the reverse.

This is the first principle again. A new look has impact in proportion to how far it is from what came just before, so the usual ways to make an arrival are ways to increase that distance:

- **Clear before it.** Let the outgoing look thin out or fade through the last bar, so the new one starts from a low baseline.
- **Start hard.** Begin the new look on the boundary with no fade-in.
- **Accent it.** Add a short layer on top of the new look that decays over a bar or two: a flash, a ring, a swell on the floods.
- **Change kind.** Make the new look a different sort of thing from the old one, not more of it. The clearest case seen so far: separate props, each with its own texture, become one picture across the whole display on the bar of the peak.

None of these is required. They are the means the sequencer has, and the term scores only the result.

More of the same is the weakest arrival. In the second run a peak was first built as the verse look about a tenth brighter, with a flare on top. The display state barely moved, the term said so, and so did the viewer. The owner's own edit left the two minutes before the peak alone and changed what the display was at the peak.

The boundary is a bar line. Sections begin and end on bars, and the lights are held to the same grid: a soft change finishes on the bar line or starts from it, and a hard one lands on it. In the second run the section boundaries came from harmony and were about one beat early. Every change built on them was early by that beat, and the viewer saw each one. A change that lands a beat off moves nothing inside this term's window, so it scores as an arrival that was not made. That is the right verdict.

T2 does not make this term redundant. T2 compares impact at single moments against a baseline of the last few seconds, and it is satisfied by any change of the right size near the right time. It cannot tell a look that snaps on the boundary from one that drifts across it, and it gives a section boundary no more weight than a drum fill.

Measured on the first song built with this theory: at g arr of 1, the first build scored 0.50 and the second, rebuilt after its viewer called the transitions weak, scored 0.18. An earlier form of this term had two parts, one for the size of the change and one for how well its sharpness matched the music's. It did not separate the two builds and was dropped.

**Free parameters.** g arr, the visual jump a display should make for a musical jump of 1. Start 1 (guess, from one song).

**Calibration.** One boundary built three ways: a two-bar crossfade, a hard cut, and a hard cut with the outgoing look cleared and an accent on top. Then the version pairs, for any pair whose rejection named the transitions.

**Falsified if.** The crossfade is preferred as often as the hard cut at boundaries where the music changes abruptly. Or the term does not separate versions rejected for weak transitions from their approved successors.

### T7. Approach

**Statement.** The display leans into an arrival. Through the bars before a big boundary, something on the display moves steadily in one direction, and the larger the arrival, the more that is expected.

```latex
r_b = \max_j \left( \left\lvert \rho_{rank}\!\left(t,\; X_j(t)\right) \right\rvert \cdot \min\!\left(1,\; \frac{\operatorname{range}(X_j)}{r_{min}}\right) \right), \qquad C_{app} = \frac{\sum_b J_b\,(1 - r_b)}{\sum_b J_b}
```

X j is display channel j summed over the display by share, sampled once a beat over the approach window W app before boundary b. ρ rank is the rank correlation of that curve with time: 1 for a steady rise or a steady fall, 0 for no direction. The second factor removes ramps too small to see. r is 1 when at least one channel ramps clearly through the whole window, and 0 when the display simply holds its look until the cut.

Any channel will do, in either direction. Motion speeding up, more of the display lighting, level rising, the colour moving away from home, or the display draining toward dark are all approaches. What they share is direction: the viewer can tell something is coming.

A build is usually added, not swapped in. The section's own look keeps playing and a rising layer goes on top of it: faster bars over the same bed, a ramp on the roof over its steady colour, a swell on the floods. Stacks exist for this. Replacing the look with a riser is a change of look two bars early, and T6 then finds less of a jump at the boundary.

Clearing and building can happen together. The bed thins out through the last bar while the rising layer on top grows. Lit area falls, motion rises, and both have direction.

The approach stays under the arrival. A rising layer that fills the display before the boundary leaves the arrival nowhere to go. In the second run an approach layer and a drum-fill surge were added over props whose own looks had just been made dimmer, and the display reached its peak level two seconds early: the light went from 39 to 38 across the first peak and fell across the second. Nothing in this term charges for that. T9 does.

This term and T1 pull against each other on purpose. T1 asks the display to be as full as the music, and a build runs ahead of the music. The playbook already names anticipation as a departure from fullness tracking. This term is what scores it.

Measured on the same two builds: the approach to each chorus scored 0.2 in the first build, where the verse look simply held until the cut, and 1.0 in the second, where a rising layer was added over the last two bars. Over all boundaries the cost fell from 0.45 to 0.37. The fall is small because the term as written expects an approach before every boundary, including a sudden stop, where the music gives no warning and the lights should give none. The next revision should weight each boundary by how much the music itself builds toward it.

**Free parameters.** W app, the approach window. Start 2 bars (guess, from one song).

**Calibration.** One chorus entry built three ways: the verse look held to the boundary, a rising layer added over the last two bars, and the verse look replaced by a riser. Then the same for a sudden stop.

**Falsified if.** The held version is preferred as often as the layered build before big arrivals. Or the layered build is preferred before a sudden stop as well, which would mean the music's own build does not matter.

### T8. Part legibility

**Statement.** Each part that is cast can be found in the lights, in the way it is meant to be followed. A part followed by timing has a prop that moves on its hits and rests between them. A part followed by feel has a prop that swells and settles with it.

```latex
Q_L = \frac{2\,a_L\,c_L}{a_L + c_L}, \qquad C_{leg} = \sum_L \pi_L\,(1 - Q_L)
```

For a part followed by timing, a is the share of the part's onsets that are answered by a pulse on its props, within the sync tolerance of M2. c is the share of those props' pulses that land on one of the part's onsets. Q is high only when both are: the prop plays every hit of the part and nothing else. For a part followed by feel, Q is the correlation between the part's level, taken phrase by phrase, and the state of its props, with negative values counted as 0. Its peaks are events and are scored by T2.

Which way a part is followed is part of the cast (L2). It is not fixed by what the part is made of. A voice is a string of onsets, and in a slow song answering each one makes the lights chatter over a line that is meant to be felt.

With a declared cast, the props are the ones the part was given. Without one, Q is taken on the prop that follows the part best, which answers a weaker question: whether the part is visible anywhere.

The sum runs over the cast layers of a section, weighted by prominence. A part the ear follows that cannot be found in the lights costs the most.

The sum runs over cast layers only. Revision 8 read as if every part found should be shown, and the second run showed the fault in that. On a song led by its voice the drums were read accurately and given their own props from the first bar, and the viewer's answer was that the mapping was right and should not be there. A part left uncast in a section costs nothing here. Whether leaving it out was right is L2's question, and L2 cannot yet answer it.

This is what separates following a part from following the grid. A prop that pulses on beats 1 and 3 is on time, and it still is not the kick: the kick also plays the pushes and the fills, and those are what make it sound like a drummer. Timing a prop to the grid answers the bar. Timing it to the part's own onsets answers the part.

The term says nothing about which prop. O2 still charges for a constant pulse on a heavy or close prop, and M1 still sends fast parts to light props.

Measured on the same two builds. In the first, small props pulsed on the beat grid: the kick scored 0.47 and the snare 0.45. In the second, the kick and the snare were read from the drum stem and each given its own props: both scored 1.00. Of everything the viewer asked for after the first build, this was the change that this term, and no other, could see.

**Free parameters.** None new. The pulse threshold is an implementation constant.

**Calibration.** One passage built two ways: small props on the beat grid, against the same props on the kick's and the snare's own onsets. Then the same with the cast swapped, so the kick's props play the snare.

**Falsified if.** The grid version is preferred as often as the version on the part's own onsets. Or the swapped cast is preferred as often, which would mean it only matters that something answers each hit, not that a part keeps its props.

### T9. Build

**Statement.** Almost every song builds to something, slow songs included, and the display builds with it. From the start of a cycle to its peak the display's light rises, the last bar before the peak stays under the peak, and what a peak has earned is not handed back at the start of the next cycle.

```latex
V_k = \sum_p \Omega_p\, x_{1,p}\, x_{4,p}, \qquad D_c = \max\!\left(0,\; \rho_{rank}\!\left(k,\; V_k\right)\right), \qquad S_c = \frac{V_{peak} - V_{before}}{V_{peak}}
```

```latex
C_{bld} = \operatorname{mean}_c\; \frac{(1 - D_c) + \max\!\left(0,\; -S_c\right)}{2}
```

A cycle is a stretch of the song that ends in a peak: verse, chorus, and whatever leads into the peak. V k is the display's light in bar k: level times lit area, summed over the props by share. D is the direction of the cycle, the rank correlation of that light with the bar number from the cycle's first bar to the last bar before its peak. S is the step onto the peak, from the last bar before it to its first bar. The two are reported separately, like the halves of T2.

Light is level times lit area on purpose. Level alone is the brightness of the pixels that are lit, so adding a dim haze over the whole display lowers it while the display is plainly fuller. In the second run that reading sent one rebuild in the wrong direction before the product was used.

The music may give no sign of the build in its loudness. The song of the second run moves about 1 dB from its first verse to its peak. Musical fullness is close to flat, T1 asks for a flat display, and a display built to that target was called boring. The build is in the arrangement: parts added, a drum fill, then the voice at the top of its range on the bar the fill ends. So the cycles and their peaks come from the music model's reading of the arrangement, not from the fullness curve, and this term is scored against them.

Within a cycle nothing is taken away. A prop that enters as part of the build stays in it. One that comes in, goes out, and comes back reads as an accident, and the viewer of the second run named it as one. The direction measure sees most of this, since each exit is a fall.

After the first peak the song has arrived. A second verse that resets to the first verse's look and repeats its climb, a little brighter, is the first cycle again. The owner's edit kept the display moving as one picture through the later verses, more quietly than at the peak. That is T3's lift applied to cycles: the return of the verse is deeper than the verse was.

Measured on six builds of one song, with the light weighted by pixel count and not yet by display share:

| Build | What changed | Direction, by cycle | Step onto each peak | C bld |
| --- | --- | --- | --- | --- |
| A | Followed the voice; no plan for a build | 0.74, 0.67, 0.73 | 0.15, 0.14, 0.11 | 0.14 |
| B | Planned as three cycles; fills with brightness ramps | 0.82, 0.79, 0.89 | 0.26, 0.25, 0.24 | 0.08 |
| C | B as edited by its owner: a whole-display layer from the first peak | 0.82, 0.06, −0.27 | 0.46, 0.24, 0.24 | 0.35 |
| D | C continued to the end, on textures | 0.91, 0.25, 0.04 | 0.05, −0.04, 0.23 | 0.31 |
| E | D with the approaches held under the peaks | 0.91, 0.37, 0.10 | 0.41, 0.28, 0.30 | 0.27 |
| F | E with the later verses reshaped | 0.92, 0.86, 0.90 | 0.27, 0.26, 0.23 | 0.05 |

Two things in this table go against the term.

- **Build A scores well and was the one called boring.** Its direction is fine. What it lacks is size: its peaks reach half the light of the later builds, and nothing changes kind. Direction without range is not a build, and the term as written has no measure of range.
- **Build C scores worst and was preferred to B.** The owner's edit nearly doubled the step onto the first peak and made the peak a different kind of thing. It also left the second and third verses running downhill, which the term charges heavily. The owner chose it anyway and called it a good start. The step and the change of kind at the peak outweighed the direction of the verses.

What the term did catch: build D lost the step onto its first two peaks, the display was no brighter after the peak than before it, and nobody noticed until the step was measured. And build F, the lowest cost, is the one that was approved and put in the show. One song cannot say how the two halves should be weighted. It does say they should not be weighted equally, as they are here.

**Free parameters.** None new. The relative weight of direction and step is 1 to 1 and is the first thing to change.

**Calibration.** One cycle built four ways: flat until the peak, a steady rise with no step, a flat verse with a large step, and a rise with a step. Then the same rise at half the range.

**Falsified if.** The flat cycle with a large step is preferred as often as the rise with a step, which would mean direction adds nothing. Or the half-range rise is rated equal to the full one, which would mean build A's fault was something else.

### Sequence cost

A whole sequence is scored by its casting cost plus its tracking cost:

```latex
\text{Cost}_{seq} = \sum_{(L,p)} \text{Cost}_{cast}(L,p) + w_7 C_{track} + w_8 C_{imp} + w_9 C_{ret} + w_{10} C_{lock} + w_{11} C_{arc} + w_{12} C_{dist} + w_{13} C_{arr} + w_{14} C_{app} + w_{15} C_{leg} + w_{16} C_{flat} + w_{17} C_{bld}
```

```latex
P(A \succ B) = \frac{1}{1 + e^{-(\text{Cost}_B - \text{Cost}_A)}}
```

The choice model applies to whole sequences as well as to single casting choices. That is what lets a rejected version and its approved successor serve as a paired comparison.

## Parameter summary

The table lists 61 parameters. They are not fitted together. Seven are fixed at published values and one is an artistic choice per song. The eight channel weights, four visual and four musical, are held at 1, and the four time constants are tied and fitted as one, until a test separates them. That leaves 42 values to fit, in five small blocks, each from its own data. A second table lists the implementation constants, which are parameters too.

| Symbol | Axiom | Meaning | Start | Basis | Method |
| --- | --- | --- | --- | --- | --- |
| K max | L1 | Most layers cast at once | 3 | Published | Fixed. Test 4 as the alternative |
| b₁, b₂ | L2 | Prominence boosts for new and melodic parts | 1 each | Guess | Section naming |
| Minimum hold | L2 | How long a new lead must last to start a section | 2 phrases | Guess | Section naming, with a call-and-response passage |
| W | L3 | Isolation window for events | 1 bar | Guess | Tap test |
| β across props | P1 | Brightness exponent for comparing props | 0.5 | Published range, choice within it a guess | Cross-prop matching |
| β within a prop | P1 | Brightness exponent for fades | 0.33 for props 5 degrees or wider, 0.5 for point-like props | Published | Fixed. Half-brightness matching as a check |
| γ | P1 | Output gamma | 2.2 | WLED default | Fixed. Fade smoothness as a check |
| τ₁ to τ₄ | P2 | Baseline time constant for each channel | 2 s each, tied | Guess, no direct research | Rated impact after dims, holds, and stillness |
| α₁ to α₄ | P2, O1 | Channel weights | 1 each, held | Guess | Paired comparisons, only if a channel test calls for it |
| Δt min | P3 | Fastest step that reads as motion | 30 ms | Published, two-flash | Fixed. Staircase as a check |
| Δt max | P3 | Slowest step that reads as motion | 200 ms | Published, two-flash | Fixed. Staircase as a check |
| κ | P4 | Field position effect on salience | 0 | Research unsettled | Staircase at two positions |
| S max | P4, O2 | Salience comfort limit | Highest sustained salience in approved sequences | Provisional, from existing work | Staircase on the lights, as refinement |
| λ | M1 | Impact ratio between metrical levels | 2 | Guess | Paired comparisons |
| δ lag | M2 | Tolerance when light lags sound | 45 ms | Published, broadcast | Fixed. Staircase as a check |
| δ lead | M2 | Tolerance when light leads sound | 125 ms | Published, broadcast | Fixed. Staircase as a check |
| t heavy | M2 | Shortest crossing time on the heaviest prop | 0.9 s | Guess, from one sequencer's report | Staircase on a heavy and a light prop |
| w φ, w θ | M3 | Elevation and size weights | 1 each | Direction published, size a guess | Logistic regression |
| Palette | M4 | Ordered colors, home color first | Per song, with a default | Artistic choice | None |
| a₁ to a₄ | M5 | Tension curve weights | 0.25 each | Guess | Linear regression |
| g | O1 | Demand gain | 1 | Guess | Paired comparisons |
| ρ s | O3 | Surface density threshold | 2 pixels per degree | Guess | Readability test |
| n min | O3 | Minimum motion steps | 8 | Guess | Readability test |
| w₁ to w₆ | O5 | Casting cost weights | 1 each | Guess | Logistic regression on clips |
| g full | T1 | Visual fullness reached when the music is completely full | From approved sequences | Provisional, from existing work | Version pairs, when there are enough |
| μ₁ to μ₄ | T2 | Musical channel weights | 1 each, held | Guess | Only if a test calls for it |
| η | T2 | Range compensation between quiet and loud songs | 0.5 | Guess | Peak impact of approved sequences across songs |
| g imp | T2 | Share of the display's possible impact reached at a song's biggest moments | From approved sequences | Provisional, from existing work | Version pairs, when there are enough |
| h | T3 | Lift expected on a return | 0.1 | Guess | Copy, deepen, redesign comparison |
| g arr | T6 | Visual jump a display should make for a musical jump of 1 | 1 | Guess, from one song | Crossfade, cut, and accented cut comparison |
| W app | T7 | Approach window before a boundary | 2 bars | Guess, from one song | Held, layered, and replaced build comparison |
| w₇ to w₁₇ | Sequence cost | Tracking cost weights, and the weights of the distinct parts and texture terms | 1 each, held for now | Guess | Logistic regression on version pairs and ratings, when there are enough |

The five fitting blocks, with what each fits:

1. **Tracking.** w₇ to w₁₇, g full, g imp, g arr, W app, η, and h, from version pairs, ratings, and approved sequences. The pairs in hand today are too few and too clustered to fit these, so the weights stay at 1 and the pairs serve as a pass or fail check.
2. **Importance.** b₁, b₂, the minimum hold, and W, from section naming and the tap test.
3. **Tension.** a₁ to a₄, from slider ratings.
4. **Casting.** λ, g, w φ, w θ, and w₁ to w₆, from paired clips on the preview, after overlapping terms are reduced.
5. **Perception.** τ, κ, S max, the across-prop β, ρ s, n min, and t heavy, from staircases and matching on the real lights. This block is a refinement. Until it runs, these stay at their starting values.

### Implementation constants

These are not fitted, but they are parameters all the same. A result can depend on any of them. They live in the defaults file with the rest, each with its value and the reason for it.

| Constant | Used in | Start |
| --- | --- | --- |
| Frame step | Every per-frame quantity | 25 ms, the xLights frame |
| Loud level of a layer | Relative level ℓ | Its 95th percentile while audible |
| Audible threshold | Layers, fullness | −55 dBFS |
| Lit cutoff | Lit area x₄ | 10% of full |
| Dimmest usable level | Level capability in O1 | 5% of full (guess) |
| Eye height | Elevation | 4 ft (guess, a seated driver) |
| Sound-kind distance | Rarity in L3 | Not yet set |
| Impact peak threshold | Which moments T2 compares | Not yet set |
| Pulse threshold | T4: when a prop counts as pulsing | Not yet set |
| Lockstep share | T4: the share of the display pulsing together that makes a moment count as lockstep | 0.5 (guess) |
| Unit threshold | T5: when props count as moving together | Not yet set |
| Arrival windows | T6: the spans compared across a boundary | One bar each side for the music, one beat each side for the lights |
| Smallest visible ramp | r min in T7 | 0.05 of a display channel's range (guess) |
| Legibility pulse threshold | T8: when a prop counts as answering a hit | A quarter of the prop's pixels rising together (guess) |
| Evenness threshold | O7: when a lit prop counts as flat | Spread of its lit pixels' level under a tenth of their mean (guess) |
| Lit share for texture | O7: when a prop counts as lit | A fifth of its pixels on (guess) |
| Cycle and peak | T9: where a cycle starts and which bar is its peak | From the music model's reading of the arrangement. Named by hand in the second run |
| Percentile for a song's big moments | P in T2 | 95th |
| Reference onset rate | Activity y₂ | 8 per second (guess, sixteenth notes at 120 BPM) |
| Loudness weighting | Layer share s | The K-weighting used in broadcast loudness measurement |
| Standard pixel output | Node output o | Not yet set. One common 12 mm RGB pixel at full white, from its datasheet |
| Surface reflectance | Node output o for wash lights | 0.5 (guess) |
| Default palette | M4 | Three colors spaced evenly around the hue circle (guess) |

## Who supplies what

The inputs fall into three groups, and only the first involves the person using the theory.

- **Supplied by the user.** The xLights layout, the song, and one real distance that sets the layout's scale, such as from the house to the street. For each flood or wash light that is not in the shipped fixture table, its rated output. For each wash light, the surface it lights. A palette is optional.
- **Computed per display.** Every prop quantity: distance, angular size, elevation, eccentricity, pixel density, illuminance, perceived weight, display share, and headroom.
- **Shipped as defaults.** The perception constants and the fitted weights in the parameter summary.

## Calibration protocol

The maintainers run calibration once to produce the shipped defaults. Users do not run it. It has nine steps, from the computed prop model to a pass or fail test on an unseen song, followed by a refinement pass on the real lights.

Judgments are made on the xLights preview first. The system has to work within what xLights provides, and the preview is what a person sequencing actually sees. The preview shows each prop's position and its size relative to the others as seen. It does not show absolute brightness, glare, or the full range from dark to bright. Seeing the real lights is a refinement step, taken when a preview judgment is in doubt.

The first source of data is existing work: version histories of finished sequences, where one version was rejected and another approved. Each such pair is a comparison that costs no new effort. Four cautions apply:

- **Labels, not order.** A later version is not always the approved one. Every pair carries an explicit label for which version was approved.
- **Reasons.** A version rejected for its texture or its colors says nothing about tracking. Every pair carries the reason for the rejection, and a test uses only the pairs whose reason it can measure.
- **Clustering.** Many pairs come from a few songs, and versions of one song are not independent. Results are grouped by song.
- **Scope.** Versions differ in many things at once. These pairs can check the tracking terms, which score a whole render. They cannot fit the casting weights, which need pairs that differ in one choice.

With the pairs in hand today, about two dozen with most from two songs, the tracking weights cannot be fitted. The pairs are used as a pass or fail check on each tracking term, and the weights stay at 1.

A second source appeared in the second run and is richer than a verdict: the viewer's own edit of a build. Comparing the saved edit with the build it started from shows what was added, what was removed, and what was moved, effect by effect. Each difference is a choice between two versions of one passage with everything else held still, which is what a casting comparison needs and what whole-version pairs lack. The reasons still have to be asked for. In the second run the reading of the edit was put to its author before it was used. The author confirmed it and added reasons the comparison could not show.

Renders, audio, and the raw judgment files are private and live outside the repository. The repository holds the fitted defaults, the fitting script, and a table of computed cost terms with the pick for each pair, with songs numbered and not named.

1. **Fix the reference position.** Pick the spot where most viewers stand or park, and record one real distance from it.
2. **Compute each prop's light.** From the layout, derive each prop's distance. Compute its illuminance from pixel count, color, controller brightness limit, and distance (axiom P1).
3. **Compute the descriptors.** Derive angular size, perceived weight, display share, headroom, pixel density, elevation, and eccentricity for every prop and group.
4. **Score the version pairs.** Compute the tracking terms for every labeled pair. Check each term against the pairs whose rejection reason it can measure, grouped by song. Set the provisional salience limit and impact gain from the approved versions. Tally the rejection reasons.
5. **Mark importance.** On three songs, name the part the ear follows in each section, and tap every moment that matters. Fit the prominence boosts and check the event ranking.
6. **Rate tension.** Track felt tension with a slider on the same three songs. Fit the four tension weights.
7. **Run paired comparisons.** Render pairs of 10-second preview clips across the three songs. Each pair differs in one casting choice. Pick the better clip.
8. **Reduce, fit, and prune.** Measure which casting terms move together and keep one from each set. Fit the remaining weights by logistic regression. Cut any term whose weight lands near zero.
9. **Test on a held-out song.** Predict at least 40 new pairs on a fourth song. The theory passes at 70% agreement or better. With only 20 pairs, 70% is too close to what chance can produce.

A failed test is useful. The pairs the model gets wrong show which axiom is missing or mis-weighted.

### Refinement on the lights

The perception block needs the real display at night, from the reference position. It runs when the display is up and is not required before the defaults ship.

- Staircases for κ and the salience limit.
- Cross-prop matching for the across-prop β.
- The dim, hold, and stillness test for τ.
- Spot checks on the constants fixed at published values.
- A re-judging of a sample of the preview pairs on the lights. Pairs whose verdict flips show which terms the preview misleads.

## First run on a real song

Revisions 1 to 7 were written before any sequence had been built or scored with the theory. Revision 8 comes after the first run: one rock song, built from the music model, scored, shown to the display's owner on the xLights preview, rebuilt from the owner's notes, and scored again. The song, the renders, and the notes are private. What follows is what the run showed about the theory.

The first build was judged surprisingly good, with five things to fix. Each one is set against what the theory had to say about it.

| What the viewer asked for | What the theory had | What revision 8 does |
| --- | --- | --- |
| The kick and snare highlighted | L1 names them as layers, but nothing scored whether a part could be seen | T8, part legibility |
| More emphasis on transitions | Nothing. T2 scores moments and gives a section boundary no special weight | T6, arrivals |
| Builds that can be seen, layered over what is playing | Nothing. Anticipation was only an allowed departure from T1 | T7, approach |
| Section changes that land on time | M2's sync tolerance, never applied to boundaries | T6 measures the lights within a beat of the boundary |
| The megatree and the matrices not always sharing an effect | Nothing | O6, distinct parts |

Three of the five were gaps in the theory, not faults in the build. A sequence could score well on every term in revision 7 and still have all three problems.

Other findings from the run:

- **Fullness tracking can be satisfied by construction.** The first build was planned from the same fullness curve that T1 scores against, so its high T1 score showed only that the build followed its plan. A term means little for a sequence generated from that term's own target.
- **Impact matching moved with the viewer's judgment.** Between the two builds the one-second correlation between visual and musical impact rose from 0.22 to 0.36. A hand-made sequence its owner approves of reaches 0.45 on the same measure.
- **Lockstep was zero in both builds.** The generator never pulsed the display together. T4 cannot see that a sequence is too cautious, only that it is too blunt.
- **Display share mattered little to the scores.** Three versions of the prop model, including a set of shares guessed by hand from one photo, changed the tracking scores by a few hundredths. Calibrating display share is not what stands between this theory and a useful sequence.
- **The music model was the weak link.** Splitting the drum stem by frequency band did not separate kick from snare, because both are broadband at the moment of the hit. Classifying each hit by the balance of its low and high energy did. Section boundaries from clustering whole bars were wrong by up to a bar in three places. The parts enter and leave on half bars, and the boundary belongs where they do.
- **A render has to be measured, not trusted.** In one build a ring effect placed on a large group left the roof and an arch run dark for about a second at each arrival. Nothing in the effect list showed it. The measured display state did.

These results come from one song, one display, one viewer, and the preview. The four new axioms are fitted to nothing. Each was run on the two builds before it was written down, and the numbers are quoted with it.

## Second run: a slow song

Revision 9 comes after a second song of a different character, as revision 8 asked for: a slow acoustic performance led by its vocal and its harmonies. It went through six versions in one day. The owner judged them on the preview, edited three by hand, and put the last one in the show. A third song, the hardest of the three, was built twice and has had one round of notes. The songs, renders, and notes are private.

What the owner asked for, against what the theory had:

| What the viewer said | What the theory had | What revision 9 does |
| --- | --- | --- |
| Each song should settle on its own set of effects. Looks carried over from the first song stood out | Nothing. The theory scores one song at a time | Open question: a show-level term |
| The drum mapping is accurate and not appropriate at the start. The song is led by the voice | L1 and T8 read as "every part found is shown". L2 ranked parts by level | L1: K is a ceiling. L2: leading is not loudness. T8 sums over cast parts only |
| The voice should be followed by its feel, with hits kept for its peaks | T8 scored a part by its onsets or by its level, fixed by what the part is made of | L2 and T8: a part is followed by timing or by feel, as cast |
| A prop came in as part of a build, went away, and came back for no reason | The unexplained half of T2, which did not single it out | T9: nothing is taken away inside a cycle |
| The peak passed with no accent. No build at all. Boring | T1 asked for a flat display, because the song's loudness is flat | T9, build. T6: change kind |
| Changes landing early or late against the bar | T6's one-beat window, with boundaries that were a beat off | T6: the boundary is a bar line. Stage 3 takes the bar grid first |
| Unless it is a big hit, almost never a plain fill. Texture is king and flat is boring | An open question since revision 7 | O7, texture |
| The whole display as a layer to build on | T4, which could be read as charging for it | T4: lockstep is about pulses. T5 is where a shared texture shows |

Other findings from the run:

- **Fullness tracking fails on a song that builds without getting louder.** This is the largest finding. The first build to be judged had no build in it, because nothing the theory measured asked for one, and it was called boring. T1 is not wrong about songs whose loudness carries their shape. It has nothing to say about a song whose shape is in the arrangement, and those are common among slow songs.
- **The viewer's edit was the best data of either run.** Comparing the saved edit with the build it started from gave seven separate lessons in one pass, each tied to a bar. A verdict on a whole version gives one, and it has to be guessed at.
- **The new build term mis-ranks two of six builds.** The table under T9 shows it. The term was kept because it caught a real regression and because its failures say what is missing: range, and the weight of the step.
- **A term's measure can mislead the builder.** Mean level of the lit pixels fell when a dim layer was added over the display, and for one rebuild that was read as the display getting emptier. Light, as level times lit area, did not have the problem. T1's visual fullness adds the two channels and should be checked for the same fault.
- **Textures halve the light.** Replacing fills with textures at the same brightness settings cut the opening minute and a half to about half its former light, and the viewer asked for more there. After the rebuild the owner still added a whole-display texture over that stretch by hand before approving it.
- **A look can undo a build from inside.** A shader written with a slow breathing cycle of its own sank through the second half of every chorus it was used in. The plan said the chorus rose. The render said it did not. A look used under a build should only climb, or should have no motion of its own in brightness.
- **Layering on a group is not what the effect list says.** A buffer rotation on a whole-display effect, a second whole-display layer under an additive one, and whole-display meteors set to take the brighter value each replaced the props underneath with black. Five blackouts were found by measuring total light for sudden falls, and none by reading the sequence. A stale render also kept showing flashes that had been deleted.
- **The music model missed again, in new places.** Sections from clustered harmony were a beat early throughout. Peaks could not be found from level at all and were set by ear: a drum fill, then the voice. The bar track that fixed the timing was the owner's, from a bar detector.
- **Contrast is a shape too.** The third song is calm and then chaotic, and the first note on it was that the lights should be the same. Chaos built as deliberate scatter, with hits thrown across unrelated props, breaks T8's assumption that a part keeps its props. That clause of T8 is untested on any song where disorder is the point.

The limits are those of the first run. One display, one viewer, the preview, and now two songs with a third begun. O7 and T9 are fitted to nothing. Each was run on the builds of the second song before it was written down, and where the numbers go against the term they are quoted with it.

## Open questions and next stages

Nineteen gaps remain in stage 1.

- **Reference viewing position.** One real distance from the viewing spot sets the scale of the whole prop model. The first run suggests the tracking scores are not sensitive to it.
- **Viewer spread.** Viewers in cars and on foot see different angles. The plan is to compute at the reference position, then check the nearest and farthest spots.
- **Hue and brightness.** P1 weights colors by luminance. Saturated colors also look brighter than their luminance predicts, and that is not yet modeled.
- **Prop interactions.** A bright prop beside a dim one changes how the dim one reads. No axiom covers this yet.
- **The arc.** T5 and the lift in T3 cover growth: larger units and more depth as the song goes on. The playbook also reserves something for the peak that no other section gets (L1). Nothing yet rewards holding one look back for a single moment.
- **Palette rules, and the solid end of texture.** O7 now charges for flat props. "Large props must never look solid" is the same measurement at the other end and has no term of its own yet. "One colour scheme across the yard" is still a playbook rule and not an axiom.
- **Who leads.** L2 cannot tell a song led by its voice from one where the voice is one part among several. The layer shares do not show it. Until something does, the lead and the parts to hold back are named by a person.
- **A build the loudness does not show.** T9 needs cycles and peaks, and in the second run they were set by ear. The music model has to find them from the arrangement: parts entering, fills, the lead reaching the top of its range. The tension curve of M5 was meant for this and has not been tried on it.
- **Range and weight in the build term.** T9 measures direction and step and not how far the display travels. It weights the two halves equally, and the one edit made by a viewer says the step matters more.
- **A show, not a song.** Looks reused from one song to the next stood out to the viewer at once. Nothing in the theory compares one song's vocabulary with another's. That needs a term over the whole show, or a rule in planning that each song draws its own set.
- **Too few independent comparisons.** The existing version pairs can check the tracking terms but cannot fit their weights.
- **One target for fullness.** g full assumes a single ratio between visual and musical fullness holds across looks. The second run measured the gap: the same plan on textures gave about half the light it gave on fills. A display of fills and a display of textures need different targets, or lit area should be measured as the share of a prop's extent that is covered, not the share of its pixels.
- **The music's own build.** T7 expects an approach before every boundary. It should expect one only where the music builds, and no measure of that exists yet. The tension curve of M5 is the likely source.
- **The musical jump.** In the first run J was computed from level and activity only. A boundary where the lead changes at the same loudness will read as small until timbre and harmony are included.
- **The same look, from a render.** O6 needs a declared cast. Telling from pixels alone that two props carry one look is not solved.
- **Too cautious.** Every term charges for doing too much or for missing a moment. Nothing charges a sequence for never taking a risk, such as never once moving the display together.
- **Identity.** The playbook's L0 (imagery, signature looks, lyrics) is outside the theory. It stays a human or planning decision.
- **Preview against lights.** The defaults are fitted to preview judgments. The preview does not show absolute brightness or glare, so the brightness exponents and the salience limit are the least certain values until the refinement pass.
- **One viewer.** The first defaults are fitted to one person's judgments. Other viewers may weigh the terms differently, so later fits should pool more people.

No further revision of these axioms is planned until the scoring mode has run on at least one real song. Three formulas in earlier revisions contradicted the document's own examples, and each would have been caught by running it. Revision 6 closes the last findings from the review of revision 5, and each of its changed formulas was run on toy numbers before it was written down. It has still not been run on a real song.

Revision 7 adds four rules drawn from another sequencer's published working notes. They are new formulas, checked on toy numbers only.

Revision 8 follows the first real run, described above. It adds O6, T6, T7, and T8, and changes no earlier formula. The next step is a second song of a different character, to see which of these findings belong to the theory and which belong to one rock song.

Revision 9 follows that second song. It adds O7 and T9, and it changes T8, which now scores a part in the way it is cast to be followed and no longer reads as a demand that every part be shown. L1, L2, T4, T6, and T7 gain text and no formula. Of revision 8's four axioms, T6 and T7 held up on the slow song and T8 did not as written. O6 was not tested: the second song's cast was declared, but no build of it doubled its heavy props. The next step is to finish the third song, where the metre is irregular and the shape is contrast and not a climb.

The remaining stages build on these axioms:

1. **Stage 2, prop model.** Compute the prop descriptors from the xLights layout and one real distance.
2. **Stage 3, music model.** Extract beats, sections, layers, prominence, events, returns, and the tension curve from audio.
3. **Stage 4, matching rules.** Implement the casting cost and the tracking cost, and produce a cast with phrase-level targets.
4. **Stage 5, calibration.** Fit the first defaults from existing version histories and preview comparisons, revise the axioms that fail, and refine on the lights.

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
- [ITU-R BS.1770](https://www.itu.int/rec/R-REC-BS.1770): the K-weighting used for layer shares (T1).
- [Krumhansl and Kessler, 1982](https://static1.squarespace.com/static/61509123dbba3159acb3709f/t/615093380580ec0880020ca5/1380667475029/KrumhanslKessler1982TracingPerceviedTonalOrg-SpatialRep-Keys.pdf): key profiles for harmonic distance (M5).
- A community sequencer's published instructions for AI-assisted xLights sequencing, December 2026: the reports behind lockstep as accent (T4), the comfortable speed on heavy props (M2), deepening on returns (T3), grouping that grows with the song (T5), and the fixed-cast view tested in O4. Restated here, not quoted.
- [Schoeffler and others, 2013](https://archives.ismir.net/ismir2013/paper/000059.pdf): summary of Huron's finding that listeners count up to three concurrent voices (L1).
- [Siedenburg and others, 2021](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2021.608684/full): voice tracking degrades less with more voices when timbres differ (L1).
