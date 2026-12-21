# 🎹 piano-sampler

> 🎹 **Learning jazz piano?** [**JazzPianoLab**](https://jazzpianolab.app/s/h7U9Af) is the full desktop app by the same author: guided courses, ear training, practice drills, advanced chord identification and VST3 instruments. **[Get it at jazzpianolab.app →](https://jazzpianolab.app/s/h7U9Af)**

A lightweight, terminal-based piano sampler written in Python. Play it from your MIDI keyboard (or your computer keyboard) and it sounds a real Steinway & Sons Model B grand piano.

[<img src="https://raw.githubusercontent.com/2coderok/piano-sampler/main/assets/sampler_preview.png" alt="piano-sampler preview" width="500"/>](https://www.youtube.com/watch?v=sa6QNgTfyXc)

*(Click the image to watch a video on how this sampler was created)*

---

## ✨ Features

- **Real-time MIDI input** — opens all available MIDI devices by default, or only the ports you choose (by name or index)
- **Computer keyboard mode** — no MIDI keyboard? Play with the `A`–`'` keys
- **Samples included** — 72 notes (C1–B6) packaged in the install and loaded in memory; nothing to download or unpack
- **Velocity sensitive** — responds to how hard you play the keys (can be turned off)
- **Sustain pedal** — MIDI CC 64, including keyboards that send "note on, velocity 0" to release a key
- **Adjustable polyphony** — set how many notes can sound at once
- **Usable as a library** — the `Sampler` class powers [Jazz Piano Trainer](https://github.com/2CoderOK/jp-trainer)

---

## 🛠 Installation

Requires Python 3.10 or newer.

**With uv** ([uv](https://github.com/astral-sh/uv) installs it as a command in its own environment):

```bash
uv tool install piano-sampler
```

**With pip:**

```bash
pip install piano-sampler
```

**From source:**

```bash
git clone https://github.com/2CoderOK/piano-sampler.git
cd piano-sampler
pip install .
```

To upgrade: `uv tool install --upgrade piano-sampler` or `pip install -U piano-sampler`.

---

## 🚀 Usage

Connect your MIDI keyboard and run:

```bash
piano-sampler
```

Running from a cloned repository without installing:

```bash
python -m piano_sampler.main
```

Press `Ctrl+C` to quit.

### Command line options

| Option | What it does |
| --- | --- |
| `--list-ports` | List MIDI input devices with their 0-based index numbers, then exit |
| `-p`, `--port PORT [PORT ...]` | Open only these MIDI ports: names, index numbers, or a mix. Default: all inputs |
| `-k`, `--keyboard` | Play with the computer keyboard instead of MIDI |
| `--polyphony N` | Most notes sounding at once (default: 32) |
| `--ignore-velocity` | Play every note at full volume, however hard the key is pressed |
| `--sustain` | Longer release when a key is let go |
| `--samples-path PATH` | Use your own `piano_samples.zip`. Default: `./piano_samples.zip` if it exists, else the samples that come with piano-sampler |
| `--version` | Show the version and exit |

### Examples

List MIDI devices:

```bash
piano-sampler --list-ports
```

Open one port, by name or by index:

```bash
piano-sampler -p "Arturia KeyStep 32"
piano-sampler -p 2
```

Open several ports at once, mixing indices and names:

```bash
piano-sampler -p 0 2 "Arturia KeyStep 32"
```

High polyphony, every note at full volume:

```bash
piano-sampler --polyphony 64 --ignore-velocity
```

### 🎛 Keyboard mode

No MIDI keyboard? Use your computer keyboard:

```bash
piano-sampler --keyboard
```

A small window opens to catch the key presses: a note plays when you press a key and stops when you let go. Keys and notes:

```text
    W   E       T   Y   U       O   P
  A   S   D   F   G   H   J   K   L   ;   '
 C4  D4  E4  F4  G4  A4  B4  C5  D5  E5  F5

 W = Db4   E = Eb4   T = F#4   Y = Ab4   U = Bb4   O = Db5   P = Eb5
```

Press `Esc` or close the window to quit.

---

## 🐍 Using it in your own code

```python
from pygame import mixer
from piano_sampler.main import Sampler

mixer.init()
sampler = Sampler(mixer, polyphony=32)  # uses the packaged samples

sampler.play(60, 100)  # middle C, velocity 100
sampler.stop(60)
sampler.stop_all()     # silence everything
```

---

## License

Code: MIT (see [LICENSE](LICENSE)).

Audio: the samples come from the Electronic Music Studios, University of Iowa: <https://theremin.music.uiowa.edu/MISpiano.html>. Please consider supporting their work.

---

## Related projects

- **[Jazz Piano Trainer](https://github.com/2CoderOK/jp-trainer)** — learn jazz piano modes and chords on your MIDI keyboard; uses this sampler for its sound
- **[JazzPianoLab](https://jazzpianolab.app/s/h7U9Af)** — the full jazz piano learning app by the same author (see below)

---

## Next step: JazzPianoLab

[<img width="700px" alt="JazzPianoLab: courses, ear training, practice drills and chord library" src="https://jazzpianolab.app/static/assets/img/illustrations/jpl_image_5.jpg" />](https://jazzpianolab.app/s/h7U9Af)

piano-sampler plays a piano. **[JazzPianoLab](https://jazzpianolab.app/s/h7U9Af)** is my larger desktop app (C++ / JUCE 8) for learning to play jazz on one:

- 📚 **Courses and bootcamps** — guided lessons you play along with on your MIDI keyboard
- 👂 **Ear training and interactive practice** — drills that listen to what you play
- ⚡ **Advanced chord identification** — names complex jazz voicings with editable chord profiles
- 🎼 **Chord library** — browse voicings and hear them
- 🎹 **VST3 instruments** and a **built-in MIDI recorder**

**[⬇ Download JazzPianoLab →](https://jazzpianolab.app/s/h7U9Af)**

This MIT project stays here and keeps working; JazzPianoLab is where new features go.
