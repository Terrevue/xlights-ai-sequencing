# xLights AI Sequencing

Prompts and code for using an AI model to sequence songs for a pixel light show in [xLights](https://xlights.org).

This is a working method from one residential display, shared so that more people can try it, break it and improve it. It is not a finished product. The AI writes and edits xLights sequence files; a person watches the result on the real lights and gives notes; the lessons go back into the playbook.

## What's here

| Path | What it is |
|---|---|
| `sequencing-playbook.md` | **Start here.** The brief we give an AI before it sequences a song: how to read the music in layers, how to cast props, how to build in passes, and how to check the result. It contains no song-specific instructions. |
| `docs/effects_reference.md` | Real xLights effect settings strings, by effect type, to copy and adjust. |
| `xsq_copy.py` | Small helper for editing `.xsq` files as text: find an element's block, add settings and palettes, add layers, save with index checks. |
| `unify_matrices.py` | Makes two matching matrices show the same thing (or one joined picture). |
| `code/analyze_song.py`, `stems.py`, `vocals.py`, `dynamics.py` | Song study: beats, bars, sections, energy, stems, vocal phrases. |
| `code/xsq_writer.py`, `xsq_timing.py` | Writing sequences and timing tracks. |
| `code/review_lights.py`, `review_families.py`, `review_audio.py`, `fullness.py`, `render_frames.py` | Verification: decode a rendered `.fseq` and measure brightness, white share, hard changes per minute, static props, and how the lights track the music. |
| `code/*_v*.py`, `letitgo_frost.py` | **Worked examples.** One script per version of a song, kept as written. They show the method applied, including reworking purchased sequences for a different layout. |
| `shaders/` | ISF shaders written for specific songs, with the palette hard-coded. |

## How we use it

1. Give the AI `sequencing-playbook.md`, a description of the display (Appendix A of the playbook) and the song.
2. It studies the song and writes a one-page plan. A person approves or changes the plan.
3. It builds the sequence with a script (one script per version), renders it through xLights, and measures the render.
4. A person watches it on the lights and gives notes in plain language.
5. The next version starts from whatever the person saved. General lessons go into the playbook.

## What's not here

- **No audio and no sequence files.** Songs are copyrighted, and several of the examples rework sequences bought from vendors. The example scripts expect you to supply your own copies.
- **No layout files.** The example scripts name the props of one particular yard (a megatree, two bush matrices, walkway arches and so on). Treat them as illustrations, not as something that will run unchanged on your display.

## Requirements

Python 3.11 for the audio tools (librosa, Demucs, Whisper); Python 3.14 for `review_lights.py` (it uses the standard library's zstd). xLights with its automation API enabled if you want scripts to render and export previews.

## Contributing

Issues and pull requests are welcome, especially:

- rules in the playbook that didn't hold on your display, with what you saw instead;
- better measurements for "too busy", "too flat" or "looks solid";
- results from giving the playbook to a different AI model.

Please don't attach copyrighted audio or purchased sequence files.

## License

MIT. See `LICENSE`.
