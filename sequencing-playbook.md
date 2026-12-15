# Sequencing Playbook

A brief for an AI (or a person) that has to turn a song into a synchronized light show from scratch.

It contains no instructions for any particular song. Every rule is written as **when the music does X, do Y, because Z**, so you can check it against the song in front of you instead of copying a look from somewhere else.

How to use it: give the AI this document, the layout description from Appendix A filled in for your display, the audio file, and (if it will write xLights files directly) Appendix B.

---

## 0. Your role and how to work

You are sequencing lights for a real display that people watch from the street, usually from a car, with the song playing on the radio. They see the whole yard at once, from one side, at night. They are not looking at a timeline.

Work like this:

1. **Study the song before placing anything.** Measure it (Part 4, step 1). Don't guess the structure from the title or from memory of the song.
2. **Write a one-page plan and stop for approval.** Changes are cheap at the plan and expensive after the build.
3. **Build in passes,** large and slow first, small and fast last.
4. **Verify with numbers, then with your eyes.** Render, measure, export a preview, and look at frames at the size a viewer sees. Say what you checked and what you didn't.
5. **The owner's edits are the new baseline.** If they change something by hand, build the next version from their saved file. Never overwrite it. Offer a risky change (a recolour, a different focal prop) as a separate version with the previous one kept.
6. **Report honestly.** "Rendered and measured, not watched in motion" is a useful sentence. Numbers are diagnostics that point you at passages to look at; they are not proof that it looks good.

---

## 1. The model

A song is a stack of layers, from the whole song down to single hits. The show mirrors that stack. Each musical layer gets its own visual layer, its own props and its own clock.

| # | Musical layer | Question it answers | Visual layer | Clock | Typical props |
|---|---|---|---|---|---|
| L0 | **Identity** | What is the song about? What world does it live in? | Palette, signature looks, motifs | Whole song | All (consistency) |
| L1 | **Arc** | Where does the energy go? Where is the peak? | Brightness, density and cast budget per section | Minutes | Whole yard |
| L2 | **Sections** | What role does each part play, and how does it differ from its neighbours? | One scene per section: bed look, colour world, cast | 10–40 s | Large props |
| L3 | **Section flow** | Does the section build, hold or recede? How is it phrased? | Shape inside the scene: ramps, phrase-level changes | 4–8 bars | Large and medium |
| L4 | **Repeating parts** | Which instruments loop or keep a groove? | Steady motifs, one prop family per part | Beat and bar | Medium and small |
| L5 | **Lead line** | What is the ear following right now? | The lead prop follows it, phrase by phrase | Phrase | One large focal prop |
| L6 | **Accents and events** | What stands out: hits, shouted words, stops, fills? Where do they recur? | Accents, rings, the rare whole-yard moment | Single events | Chosen by event size |
| L7 | **Transitions** | How does the music get from one section to the next? | Cut, crossfade, ramp or release | 0.3–5 s | Whole yard |
| L8 | **Returns** | What comes back? Same, bigger or changed? | The same look returns, changed only as the music changed | Across the song | Same props as before |

### The core principle

> **How full and how dramatic the lights are should match how full and how dramatic the music is, at every time scale, and changes in the lights should have the same shape as the changes in the music.**

**Musical fullness** is how much is sounding and how hard: how many parts are active, how loud each is relative to its own loud level, how many onsets per second, and how wide the register is.

**Visual fullness** is the yard's mean brightness, the share of props lit at all (the cast), how often things change, and how bold the colours are.

A change in fullness has four qualities, and the visual copies each one:

| Quality | In the music | In the lights |
|---|---|---|
| Depth | How big the change is | How big the visual change is |
| Speed | Sudden, over a bar, over a phrase | Cut, fade, ramp |
| Duration | A gap under a bar, or a whole section | How long the new state is held |
| Contrast | How different the moment is from its surroundings | How rare the gesture is |

### Four principles that follow

1. **Every visual change needs a musical change under it.** If nothing changed in the music, nothing changes in the lights. A big musical change earns a big visual change.
2. **The bigger the prop, the slower and smoother it moves.** Small props can hit the beat. Medium props move through the bar. Large props follow phrases and sections. A whole surface pulsing on a short clock is the single most common cause of "too busy".
3. **Size means what the viewer sees, not the prop's dimensions.** A row of modest props standing right in front of the audience fills more of the view than the house behind them. Treat anything that fills the view as large.
4. **Fullness and rate are separate axes.** A show can follow the music's loudness well and still feel frantic because big props flash on every beat. A show can be calm and still feel flat because it is equally full in quiet and loud passages. Check both.

### When not to mirror

Each of these must be written in the plan with its payoff:

- **Anticipation:** the lights start to build a beat or two before the audible build. Rare.
- **Holding back:** keep an early chorus under the music's fullness to save headroom for the last one. If the final chorus is musically identical to the first, it can simply repeat.
- **Meaning over loudness:** a quiet line that matters in the lyrics can get one bold single-prop moment.

---

## 2. Reading each layer

### L0 Identity: palette and signature looks

**Gather:** title, lyrics, theme, key and mode, tempo, instrumentation, and how many distinct "worlds" the song has (a world is a recurring section type with its own sound, such as a sparse verse against a full chorus).

**Decide:**
- **A small palette for the whole song:** 2–3 colours per world plus one neutral, usually 4–5 colours in total. Write them down as exact values and use only those.
- **Signature looks:** 2–4 textures or shaders that depict the song's imagery. They return through the song so it reads as one piece.

**Rules:**
- **Colour belongs to the world, not the section.** When a section returns, its colour returns. A new colour appears only for something new in the music: a key change, a bridge, the finale.
- **One colour scheme across the whole yard at any moment.** A yard where each prop has its own colours reads as chaos even when the timing is perfect. Consistent colour matters as much as speed.
- **Prefer saturated, single-channel colours for anything that covers long pixel runs.** They keep their hue. Mixed whites drift.
- **Use full white sparingly and never as a blanket.** Long runs with uneven power show yellow patches at full white. Where the music calls for "white", use a light tint (ice blue, warm gold) as the base and put white in as sparkles or thin highlights on top.
- **Hold strong red back.** It dominates everything near it. Give it a job (one world, one accent) instead of using it as a default.
- **Laid-back songs get laid-back lights:** roughly half the visual tempo you would first reach for, one uniform colour scheme, and one effect theme per section.

### L1 Arc: the whole-song energy plan

**Measure:** energy per section (loudness, onset density, number of active parts). Mark the global peak, the secondary peaks and the lowest valley.

**Decide** a budget per section: mean brightness, cast size, and whether the section gets a new layer or look.

**Rules:**
- **Rank, don't just scale.** Give the peak something no other section gets: the largest cast, a new layer, a whole-yard gesture. If every chorus is lit at 100 %, the last one can't be bigger.
- **Hold props back early.** Quiet openings use a few props. Props join as instruments join.
- **The valley before the peak matters as much as the peak.** Contrast is what reads as "big".
- **Save a look nobody has seen for the peak.**
- **A long build needs one visible thing that spans it:** a song-long variable (height, colour temperature, number of props involved) or a progress device that advances step by step. Sections that are each lit well don't add up to an arc unless something carries across them.

### L2 Sections: one scene each

**Measure:** section boundaries from changes in timbre, harmony, loudness and density. Label each by role and by what changed from the previous section: which parts entered or left, the loudness change, the tempo feel (normal, half-time, double-time), the key.

**Decide** per section: a bed look on the large props, a colour world, and a cast.

**Rules:**
- **The cast follows the instrumentation.** When a part enters, a prop family enters. When it leaves, the props leave. You can "see" the band.
- **One effect theme per section.** A section that uses five unrelated effect types looks like five songs.
- **Half-time or double-time feel:** change the clock of the medium props; the large props slow or quicken with it.
- **Breakdown** (the groove thins to drums plus something airy): one idea at a time. Either one shared simple motif across every prop that is on, or one textured focal prop carrying the passage. The thinner the music, the fewer ideas on screen.
- **Solo or instrumental section:** the lead role passes to the soloing instrument. The vocal props rest or drop to the bed.
- **Casting is per section, not fixed for the song.** Rank each section's elements by how prominent they are in that section and give the dominant one the most visible props there. If a drum roll *is* the section, it belongs on the big props for that section.

### L3 Section flow: shape inside the section

**Measure:** phrase length (usually 4 or 8 bars), the energy slope inside the section, and where each sung line starts and ends and whether each is louder or higher than the last.

**Rules:**
- **Repeat inside a phrase, change at the phrase edge.** Repetition makes it readable; the change is the reward.
- **A rising section rises visibly:** each line's visual peaks higher (more props, wider reach, a step up). A flat section stays flat and lets the detail carry it. A falling section thins out.
- **Static is not the same as unchanging.** A part that holds steady still gets gentle motion at its prop's clock: a flicker, a slow chase, a drifting texture, a wash that breathes once a bar. A frozen colour reads as "off" or "broken", not "calm".
- **No reliable grid** (spoken intro, rubato, live drift, a tempo change): time the big props from breaths, stressed words and line endings. Start bar-clock effects only when a pulse is audible. Check downbeats on both sides of a tempo change.
- **Trust the ear over the stems when they disagree.** Crowd noise keeps a stem "active". A lead and a choir can share one stem. A master fade lowers every stem at once. Add or remove a prop family only when a distinct part audibly enters or leaves.

### L4 Repeating parts: grooves and figures

**Measure** per part: onset times, strength and regularity. Split drums into kick, snare and hats. Fingerprint each repeating figure so you can find it elsewhere in the song.

**Rules:**
- **One prop family per part, for as long as the part plays.** The same figure gets the same props everywhere it occurs. That is how the audience learns which prop is which instrument.
- **Match the rate of the part to the size of the prop:** per-beat parts on small props, per-bar figures on medium props, anything slower than a bar may use large props.
- **Assign by register:** low sounds on low props (ground-level props, floods), high sounds on higher props.
- **Call and response:** same contour and palette, with the answer on a second location, starting on its real entrance.
- **Fragmentation before an arrival:** when a hook shortens from four beats to two to one, shorten the same small-prop path in proportion and keep its colour and origin.
- **Syncopation:** keep a steady low-contrast pulse on a medium prop as the reference and put the off-beat accents on small props.
- **A long unchanged groove doesn't need full attention the whole time.** Light it fully when it is new or exposed; let it recede when the lead or an accent matters more.

### L5 Lead line: what the ear follows

**Measure:** at each moment, which part is most salient: loudest relative to its own average, most melodic, newest. Usually the voice. Use the vocal stem's level as the truth; pitch detection misses breathy or processed vocals.

**Rules:**
- **A lead prop follows the lead line at phrase level, not note by note.** One swell per sung line. No per-syllable flicker on a large prop.
- **If a prop is "the voice", its effect has to reflect what the voice is doing.** A looping swirl that ignores the vocal is decoration, not a lead.
- **Counter-melody:** give it its own linear prop and map pitch to position. A row of identical props is a keyboard.
- **Sparse, ringing notes can echo** outward along that row and fade. On dense lines echoes smear.
- **When the lead changes instrument, the lead prop changes.**
- **An overlapping handoff:** keep the old look through its release and start the new one on its first exposed note.

### L6 Accents and events

**Measure** events as moments that differ sharply from their surroundings: transients well above the local level, separated or held words, stops under a bar, fills rising into a boundary, key changes and out-of-progression chords. Then find recurrences. A one-off and an event that recurs in every chorus get different treatment.

**Size the response to the event:**

| Event size | Example | Response |
|---|---|---|
| Local | A snare hit, a stab | One small prop, one hit |
| Phrase | A shouted word | A ring or swell on the lead prop |
| Section | A fill into a chorus, a stop | A transition gesture (L7) |
| Song | The climactic line, the final hit | A whole-yard gesture, a handful per song at most |

**Rules:**
- **Show intensity with shape, motion and duration, not with brightness, white, or a colour swap.** A louder note can travel further, last longer, or involve more of the prop. Turning the brightness up exposes power problems and flattens the look.
- **Rings, not strobes.** An accent on a large prop expands outward and fades.
- **Beat emphasis on big textured props** works best as a short shaped hit (a quick spiral or burst that fades over most of the beat) over a dim slow bed, so the prop never drops to black between hits. Thin chases look weak on large surfaces.
- **Whole-yard moments are rare.** They are justified only when the event is the most salient thing in its section and sits at or near an arc peak. If you want one on every chorus downbeat, it's too many. Constant whole-house flashing is the thing viewers find most distracting.
- **A recurring event gets the same response each time,** escalated only if the music escalates.
- **Hits land on their marks.** Snap each accent to the measured onset. Repeated strokes on one prop each need their own decay or only the first shows. Effects that "grow" need a short hard attack under them for sharp hits.
- **An isolated hit gets hit-and-fade:** fast attack, decay faster than the sound.
- **An expected hit that never comes:** leave the light out too. The gap becomes visible.
- **Tension without loudness:** on an unresolved chord, hold a gesture just short of closing and complete it when the harmony resolves.

### L7 Transitions

A transition is the core principle applied to a boundary. Measure the depth, speed and duration of the fullness change and give the lights the same shape.

**Cue priority when cues disagree:**
1. Mark what stays audible through the boundary.
2. The lead line keeps its prop by default: a thin thread of its look stays on.
3. Accompaniment changes control the supporting cast: the props carrying parts that dropped out dip with them.
4. A full blackout through a continuing lead is a deliberate override. Write down what it sets up and the beat or word where it resolves.

| What the music does | Visual transition | Why |
|---|---|---|
| Drums and/or bass drop out for under a bar, then the next section arrives fuller | Dip the props carrying the dropped parts; the lead keeps a thread; everything arrives together | The music inhales; the arrival lands harder |
| Everything stops, lead included | Fade to black into the gap, then a full arrival | Black is visual silence |
| The next section switches colour world | Change palette on the arrival | The new palette reads as new, not as a blend |
| The sound overlaps the boundary | Crossfade on separate layers, about a bar | No gap in the sound, so no gap in the light |
| A fill builds into the boundary | A ramp: small props take the strokes, the lead prop one continuous rise, ambient props swell; release on the downbeat | A fill is accumulation; per-hit flashes on big props are noise |
| Sudden stop with silence after | Hit and fade, then hold dark | Match the silence |
| Master fade | Keep the cast and taper the whole scene | Nothing left, so nothing leaves |
| Parts drop out one by one | Remove each family at its part's exit | The band leaves; so do the props |

**Rules:**
- **The arrival is where the new section is *heard* to arrive,** even if that is half a beat before the bar line.
- **Check every "stop" part by part.** If one instrument rings on, it is not a blackout.
- **Fade into a cut.** Anything running into black fades over a short moment so the yard doesn't snap off, unless the plan calls for a hard cut.
- There is no rule "go dark before choruses". On a song where the band plays straight through, the answer is a crossfade or a ramp.

### L8 Returns

**Measure:** repeated lyrics, melodies or onset patterns. Align each return to the original from the stems (not the full mix) and correct for tempo drift.

**Rules:**
- **Same material, same look.** Recognition is the payoff.
- **The arrangement earns every addition.** An unchanged return repeats unchanged. A stripped return keeps the motif on fewer props. For each audible difference, name the one visual parameter that answers it.
- **A lifted return can rise without getting brighter:** move the motif higher or wider at the same level.
- **Copy and retime accents for a repeated passage** instead of re-deriving them from scratch.

---

## 3. Props and their roles

Cast props by **size as seen** (which layer they can carry) and by **shape** (what they can express).

| Shape | Expresses | Good for |
|---|---|---|
| Cone or tree (one focal point) | A centre that things radiate from | The lead line, rings, effects spreading outward |
| Screens (matrices) | Images, textures, text | Shaders, video, words; following or contrasting the focal prop |
| A row of identical props | Position: a keyboard or a timeline | Pitch to position, echoes, chases, depth sweeps |
| Outlines (roof, eaves, windows) | The frame: the house's pulse | Bar clock, slow passes, line-by-line steps |
| Floods | Ambience | Section colour, the last stage of a build, slow swells |
| Small scattered props | Rhythm | Beat-level parts, split by height |

**Rules:**
- **Large props must never look solid.** A flat single colour on a big tree or matrix reads as a block. Use texture: shaders, thin lines, rings, gradients. A whole-house effect that only clips a slice of itself onto a big prop also renders flat there.
- **Judge a large prop by what changes across its whole surface.** A ring crossing quickly while most of the surface is stable is fine. The whole surface pulsing is not.
- **Matched props act together.** Two identical screens show either the same thing or one joined picture, never two unrelated things. They may follow the focal prop, or play a deliberate contrasting role (a second world, a pair, two voices answering) when the song asks for it.
- **Props close to the viewer get slow, textured effects,** even if they are physically small.
- **Big things grow outward from the focal prop.** The order of growth tells the eye where the event started.
- **Put an effect on a group when several props do the same thing.** One effect on an existing group is easier to keep in sync and easier for a person to edit than a copy per prop. Go per prop only when the props really do different things.
- **Text over a moving background:** dim the background while the words show and use a warm, plain colour. Small matrices can't carry faces or long words; draw short words to fit.
- **Custom shaders:** hard-code the song's palette in the shader, make it aware of the prop's aspect ratio, and crossfade between looks by alternating two layers with overlapping fades.

---

## 4. Procedure for a new song

1. **Study** (automatic where possible):
   - separate the stems (drums, bass, vocals, other; piano and guitar if available);
   - word timings from the vocal stem;
   - per-stem onsets and envelopes, beat and bar grid (tempo is not always constant; snap locally);
   - sections with "what changed" labels;
   - the energy arc;
   - the lead part over time;
   - events (stops, fills, accents, key changes);
   - repeats and returns.

   Write the result down as a song map covering L0–L8.

2. **Plan** (one page, for approval):
   - palette and worlds, as exact colours;
   - the arc ranking and where the peak is;
   - a scene per section: bed, colour world, cast, effect theme;
   - the lead prop plan;
   - the event list with a response size for each;
   - each transition with its reason;
   - one entry per return: the motif, what is audibly different, the one visual parameter that shows it. "Unchanged" is a valid entry.

   **Stop here and get the plan approved.**

3. **Build in passes,** each on its own layers:
   1. **Flow:** the song-long variable or progress device that shows the arc.
   2. **Themes:** one bed per section per large prop, never static.
   3. **Major elements:** the dominant part of each section on the most visible props.
   4. **Minor elements and accents:** imagery from this song's lyrics and theme. Don't reuse another song's signature gesture as a default.
   5. **Edges:** stops, endings and transitions.

   Clip each role's effects to the times its part is actually audible (a mask from its stem envelope). Set the mask threshold from the quietest passage where the part still plays. Then "the cast follows the instrumentation" happens automatically at every stop.

4. **Verify** (Part 6), export a preview, and look at frames.

5. **Review with the owner,** then build the next version from whatever they saved.

### Reworking an existing or purchased sequence

- **Keep** beat-level effects on small props, and text, pictures and deliberate one-off moments.
- **Strip** fast effects from large props and stacked short whole-house effects; these are what make an imported sequence feel chaotic.
- **Recolour** what remains to the section palette. Single-colour vendor palettes read as "solid colours".
- **Author** new beds for the large props, section by section.
- **Map by shape and activity,** not by name: a vendor's busy beat group goes to your small props, never to your large ones. Map cycles across a row of props to position along the row, not to pieces of a single prop.
- **Check for dark stretches** after mapping. Intros and bridges are often on a whole-display group that a one-to-one mapping misses.

---

## 5. Self-checks while designing

Ask these at every moment of the song:

1. What is the ear following right now? Is the lead prop following it?
2. What changed in the music since the previous bar? Is the visual change the same size?
3. Did anything stop? Is the yard quiet there too?
4. Is this new material or a return? If a return, does it look like the first time, changed only as the music changed?
5. Where are we in the arc? Am I spending brightness or whole-yard moments I'll need for the peak?
6. Is any large or near-the-viewer prop changing faster than a phrase, or looking solid?
7. Is everything on screen in the section's palette? Is there a blanket of white anywhere?
8. Does this section have one effect theme, or several fighting each other?
9. Is anything lit but frozen?

---

## 6. Verification

Render the sequence and measure the rendered output, not the effect list. Treat every number as a flag to inspect, then look at the flagged passage at viewer size and real speed.

| Check | What to look for |
|---|---|
| **Hit timing:** light onset against the audio onset on the prop meant to carry it | Within a frame or two; every stroke in a roll produces its own visible jump |
| **Hard changes per minute, per prop family:** a large share of the family's pixels changing sharply within one frame | Near zero on large and near-viewer props; every one that remains is tied to a planned event |
| **Yard-wide jumps:** half or more of all pixels rising sharply within a frame or two | Each tied to a planned arrival or climax; flashes and slow washes counted separately |
| **Solid look:** variation across a large prop's lit pixels | Clearly textured; confirm by eye, since a near-solid field with a few dark pixels can pass |
| **White share:** fraction of the yard near white, per second | No sustained blanket; peaks only where planned |
| **Static lit props:** lit time with no frame-to-frame change for a second or more | About zero |
| **Arc:** mean brightness and cast per section | Follows the plan; quiet passages leave headroom; the peak section is the fullest |
| **Fullness tracking:** musical against visual fullness, phrase by phrase | List every phrase where they move in opposite directions and justify or fix it |
| **Transitions against the plan** | Planned blackouts reach black over their fade; dips keep the lead's thread; arrivals land on the planned beat or word |
| **Palette** | Only the planned colours appear |
| **Dark stretches** | None that the music doesn't call for |
| **Direction of travel** for sweeps and chases | Matches the intended direction across the props |

---

## Appendix A: Describe the display (fill in before use)

The method needs to know the display. Give the AI:

- **Each prop or group:** name, shape class from Part 3, pixel dimensions, position (left to right, front to back, height) and distance from the viewer.
- **Which props are large *as seen*,** including small props that stand right in front of the audience.
- **Rows of identical props** and their order (these are your keyboards and timelines).
- **Matched pairs** that must act together.
- **Existing groups** and what each covers.
- **Power limits:** which runs show colour shift at high white, and any brightness caps.
- **The focal prop** (usually the largest tree or screen).
- **House rules** from the owner: colours to avoid, effects they dislike, how often whole-yard moments are welcome.

## Appendix B: Notes for writing xLights sequences directly

Skip this appendix if a person will place the effects by hand.

- Sequence files are XML. Times are whole milliseconds on the sequence's frame grid (commonly 25 ms). Effects on one layer must not overlap.
- Effects refer to settings and palettes by index into two tables. After any programmatic edit, confirm that every index is in range and that each effect's settings entry really belongs to its effect type. Empty table entries written as self-closing tags can shift every later index by one.
- Layer order matters: the first layer of an element is on top. With model blending on, a later element replaces an earlier one only where its own pixels are non-black, so put a dim opaque base under any layer meant to cover what is beneath it.
- A group renders as one buffer, so shapes span the whole group. Use a per-model buffer style when each member should show the whole effect.
- An overlay across the whole display goes on an all-props group placed last, with a shader whose alpha equals its intensity. With alpha fixed at 1, its black wipes out the scene.
- Shaders: some names are reserved and render white; palette substitution maps only the first few palette slots; hue adjustment does not affect shaders in their default mode; start time is controlled by the lead-in setting.
- A value curve that shrinks a rotating effect's speed can alias into a strobe. Use a fixed slow value.
- Sparkles set in the palette add white sparkles over an effect's own colour, which is the easy way to replace a white blanket.
- Render, then measure the rendered frame data. Export the house preview and check frames from it. Saving before rendering leaves empty output.
- xLights rewrites some settings when a person saves the file. Compare versions by layer, start, end and effect type, not by raw text.
- Work on copies. Never save over a sequence a person has open or has edited.
