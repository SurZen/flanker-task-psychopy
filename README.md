# Flanker Letters Task (Modified Eriksen) — Clean PsychoPy Build

This package implements the **letter-based modified Eriksen Flanker task** per the specifications in your uploaded study documents.

## Design
- **10 blocks × 40 trials = 400 trials**
- 5-letter strings; respond to **center letter**
- Congruent: `AAAAA`, `BBBBB`
- Incongruent: `AABAA`, `BBABB`
- Mapping reversal across paired blocks of each letter set (A vs B)
- Mid-task break after block 6 (default 120 s)

## Timing (seconds)
Configured in `config.json`:
- blank: 0.100
- fixation: 0.700
- flankers-only: 0.135
- full string: 0.265  (total stimulus exposure = 0.400)
- fixation: 0.600
- response window: 1.000 (from flanker onset)
- WRONG feedback: 0.500 (incorrect/timeout only)

## Controls
- Respond: **LEFT arrow** / **RIGHT arrow**
- Start: **SPACE**
- Quit: **ESC**

## Folder layout (simple + modular)
- `run_flanker.py` : main task
- `config.json` : tweak timing, keys, display, letter sets
- `conditions/` : block order + per-letter-set trial templates
- `input_device.py` : input layer (easy to extend for Chronos/HID/joystick)
- `task_io.py` : placeholder for TTL/trigger outputs (add backends later)
- `shuffle.py` : constrained shuffling helper
- `data/` : created at runtime for output CSV files

## Run
From this folder:
```bash
python run_flanker.py
```

## Running examples

- Dry-run (no GUI, writes CSV only):

```bash
python run_flanker.py --dry-run
```

- Normal run (PsychoPy; shows GUI):

Use the PsychoPy runner or a Python that has PsychoPy installed. From a PsychoPy console or environment:

```bash
python run_flanker.py
# or if your PsychoPy uses pythonw:
"C:\Program Files\PsychoPy\pythonw.exe" run_flanker.py
```

If you see a PsychoPy plugin-index warning at startup, it is typically harmless and can be ignored.
## If it 'freezes' on the instruction screen (macOS fullscreen)
- Click once on the task window to ensure it has focus.
- If using PsychoPy Runner, make sure the Runner window isn't capturing focus.
- In macOS: System Settings → Privacy & Security → **Input Monitoring** (and possibly **Accessibility**) → enable PsychoPy.
- ESC quits.
