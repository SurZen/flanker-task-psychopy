#!/usr/bin/env python
"""
Simplified Flanker Letters Task
- Keeps core trial timing and behavior from original
- Avoids fragile PsychoPy app/plugin internals by importing PsychoPy lazily
- Provides `--dry-run` (no GUI) and console participant entry
- Uses psychopy only for display/keyboard when available and requested

Usage:
    python run_flanker_simple.py [--dry-run] [--no-gui]

If `--no-gui` is used (or PsychoPy not installed) the script runs a dry, CSV-only run.
"""
from __future__ import annotations
import os
import csv
import json
import argparse
import random
from datetime import datetime
from typing import Dict, Any, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))

# Try to import PsychoPy lazily; the script will run in --dry-run without psychopy
_psychopy_available = False
visual = core = event = gui = None
try:
    from psychopy import visual, core, event, gui  # type: ignore
    _psychopy_available = True
except Exception:
    _psychopy_available = False

# Try to reuse shuffle_with_max_run from workspace shuffle.py
try:
    from shuffle import shuffle_with_max_run
except Exception:
    def shuffle_with_max_run(trials, field: str, max_run: int, seed: Optional[int] = None):
        # fallback: simple random.shuffle
        random.shuffle(trials)
        return trials


def load_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def read_csv(path: str) -> List[Dict[str, str]]:
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


FIELDNAMES = [
    "participant_id","session","timepoint",
    "block_num","pair_id","mapping","letter_A","letter_B",
    "trial_in_block","global_trial",
    "congruency","stim","target","flanker",
    "correct_key",
    "resp_first","rt_first","resp_final","rt_final",
    "self_corrected","correct_final","timeout",
    "t_flanker_onset","t_target_onset"
]


def correct_resp_name(target: str, flanker: str, left_key: str, right_key: str) -> str:
    """Return the correct response key for a same/different task.

    LEFT (left_key) = SAME (center equals flankers)
    RIGHT (right_key) = DIFFERENT
    """
    same = (flanker != "" and target == flanker)
    return left_key if same else right_key


def load_instructions(dirpath: str) -> List[str]:
    pages = []
    for name in ("page1.txt", "page2.txt", "page3.txt"):
        p = os.path.join(dirpath, name)
        try:
            with open(p, "r", encoding="utf-8") as fh:
                pages.append(fh.read())
        except Exception:
            pages.append("")
    return pages


def run_task(cfg: Dict[str, Any], out_path: str, info: Dict[str, str], dry_run: bool = False, no_gui: bool = False):
    # Timing values (seconds)
    t = cfg.get("timing_s", {})
    blank = float(t.get("blank", 0.1))
    fix1 = float(t.get("fix1", 0.7))
    flank_only = float(t.get("flankers_only", 0.135))
    full = float(t.get("full_string", 0.265))
    fix2 = float(t.get("fix2", 0.6))
    resp_win = float(t.get("response_window", 1.0))
    fb = float(t.get("wrong_feedback", 0.5))
    break_after = int(t.get("break_after_block", 6))
    break_dur = float(t.get("break_duration", 120.0))

    keys = cfg.get("keys", {})
    left_key = keys.get("left", "left")
    right_key = keys.get("right", "right")
    start_key = keys.get("start", "space")
    quit_key = keys.get("quit", "escape")

    # Load blocks and prepare output
    blocks = read_csv(os.path.join(HERE, "conditions", "blocks.csv"))

    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    if dry_run or no_gui or not _psychopy_available:
        # CSV-only run
        with open(out_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDNAMES)
            w.writeheader()
            global_trial = 0
            for b in blocks:
                block_num = int(b["block_num"])
                pair_id = b["pair_id"]
                letter_A = b["letter_A"]
                letter_B = b["letter_B"]
                mapping = b.get("mapping", "A").upper()

                trials = read_csv(os.path.join(HERE, "conditions", f"trials_{pair_id}.csv"))
                trials = shuffle_with_max_run(trials, field="congruency", max_run=int(cfg.get("design", {}).get("max_same_congruency_in_a_row", 3)), seed=None)

                for i, tr in enumerate(trials, start=1):
                    global_trial += 1
                    stim_str = tr["stim"]
                    target = tr["target"]
                    flanker = tr.get("flanker", "")
                    congr = tr.get("congruency", "")
                    corr_key = correct_resp_name(target, flanker, left_key, right_key)

                    row = {k: "" for k in FIELDNAMES}
                    row.update({
                        "participant_id": info.get("participant_id", ""),
                        "session": info.get("session", ""),
                        "timepoint": info.get("timepoint", ""),
                        "block_num": block_num,
                        "pair_id": pair_id,
                        "mapping": mapping,
                        "letter_A": letter_A,
                        "letter_B": letter_B,
                        "trial_in_block": i,
                        "global_trial": global_trial,
                        "congruency": congr,
                        "stim": stim_str,
                        "target": target,
                        "flanker": flanker,
                        "correct_key": corr_key,
                    })
                    w.writerow(row)
        print(f"Dry-run complete. CSV written to: {out_path}")
        return

    # GUI run path (PsychoPy must be available)
    win = visual.Window(fullscr=bool(cfg.get("display", {}).get("fullscreen", False)), color=cfg.get("display", {}).get("bg_color", "black"), units="height")
    txt_color = cfg.get("display", {}).get("text_color", "white")
    font = cfg.get("display", {}).get("font", "Arial")
    h = float(cfg.get("display", {}).get("stim_height", 0.08))
    wrap = float(cfg.get("display", {}).get("wrap_width", 1.5))

    fixation = visual.TextStim(win, text="*", color=txt_color, font=font, height=h)
    stim = visual.TextStim(win, text="", color=txt_color, font=font, height=h)
    wrong = visual.TextStim(win, text="WRONG", color=txt_color, font=font, height=h*0.9)

    instr_pages = load_instructions(os.path.join(HERE, "instructions"))

    def show_text(text: str):
        msg = visual.TextStim(win, text=text, color=txt_color, font=font, height=h*0.5, wrapWidth=wrap)
        msg.draw(); win.flip()

    # Participant must press SPACE to continue through instruction pages
    for p in instr_pages:
        show_text(p)
        event.clearEvents()
        while True:
            keys = event.getKeys()
            if quit_key in keys:
                win.close(); core.quit()
            # require start key (space) only
            if start_key in keys:
                break
            core.wait(0.01)

    # Main trial loop
    global_trial = 0
    trial_clock = core.Clock()

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDNAMES)
        w.writeheader()

        for b in blocks:
            block_num = int(b["block_num"])
            pair_id = b["pair_id"]
            letter_A = b["letter_A"]
            letter_B = b["letter_B"]
            mapping = b.get("mapping", "A").upper()

            # For this task, S = SAME, D = DIFFERENT
            blk_msg = f"Block {block_num}\n\nS = SAME\nD = DIFFERENT\n\nPress {start_key.upper()} to start."
            show_text(blk_msg)
            event.clearEvents()
            while True:
                keys = event.getKeys()
                if quit_key in keys:
                    win.close(); core.quit()
                # require space to start block
                if start_key in keys:
                    break
                core.wait(0.01)

            trials = read_csv(os.path.join(HERE, "conditions", f"trials_{pair_id}.csv"))
            trials = shuffle_with_max_run(trials, field="congruency", max_run=int(cfg.get("design", {}).get("max_same_congruency_in_a_row", 3)), seed=None)

            for i, tr in enumerate(trials, start=1):
                global_trial += 1
                stim_str = tr["stim"]
                target = tr["target"]
                flanker = tr.get("flanker", "")
                congr = tr.get("congruency", "")

                corr_key = correct_resp_name(target, flanker, left_key, right_key)

                # Pre-trial blank
                win.flip(); core.wait(blank)
                # Fixation
                fixation.draw(); win.flip(); core.wait(fix1)

                # Flankers only (7 on each side, center removed)
                flankers_only_text = stim_str[:7] + " " + stim_str[8:]
                stim.text = flankers_only_text; stim.draw(); win.flip()
                trial_clock.reset();
                t_flanker_onset = trial_clock.getTime()
                core.wait(flank_only)

                # Full string
                stim.text = stim_str; stim.draw(); win.flip()
                t_target_onset = trial_clock.getTime()
                core.wait(full)

                # Fixation 2
                fixation.draw(); win.flip(); core.wait(fix2)

                # Notify participant to respond and mark response-window onset
                respond_msg = visual.TextStim(win, text="Respond now", color=txt_color, font=font, height=h*0.6, wrapWidth=wrap)
                respond_msg.draw(); win.flip()
                t_resp_onset = trial_clock.getTime()

                # Collect responses using a blocking waitKeys for the response window
                resp_first = ""; rt_first = ""; resp_final = ""; rt_final = ""; self_corrected = 0; correct_final = 0; timeout = 0
                event.clearEvents()
                keys = event.waitKeys(maxWait=resp_win, keyList=[left_key, right_key, quit_key], timeStamped=trial_clock)
                if not keys:
                    timeout = 1
                    correct_final = 0
                else:
                    for k, tstamp in keys:
                        if k == quit_key:
                            win.close(); core.quit()
                        if k not in (left_key, right_key):
                            continue
                        if resp_first == "":
                            resp_first, rt_first = k, tstamp
                        resp_final, rt_final = k, tstamp

                if resp_final == "":
                    timeout = 1
                    correct_final = 0
                else:
                    correct_final = 1 if resp_final == corr_key else 0
                    if resp_first != "" and resp_first != corr_key and correct_final == 1:
                        self_corrected = 1

                if timeout or (correct_final == 0):
                    wrong.draw(); win.flip(); core.wait(fb)

                row = {k: "" for k in FIELDNAMES}
                row.update({
                    "participant_id": info.get("participant_id", ""),
                    "session": info.get("session", ""),
                    "timepoint": info.get("timepoint", ""),
                    "block_num": block_num,
                    "pair_id": pair_id,
                    "mapping": mapping,
                    "letter_A": letter_A,
                    "letter_B": letter_B,
                    "trial_in_block": i,
                    "global_trial": global_trial,
                    "congruency": congr,
                    "stim": stim_str,
                    "target": target,
                    "flanker": flanker,
                    "correct_key": corr_key,
                    "resp_first": resp_first,
                    "rt_first": rt_first,
                    "resp_final": resp_final,
                    "rt_final": rt_final,
                    "self_corrected": self_corrected,
                    "correct_final": correct_final,
                    "timeout": timeout,
                    "t_flanker_onset": t_flanker_onset,
                    "t_target_onset": t_target_onset,
                })
                w.writerow(row)
                f.flush()

            # Break between blocks
            if block_num == break_after and break_dur > 0:
                show_text(f"Break. Resuming in {int(break_dur)} seconds.")
                core.wait(break_dur)

        show_text("Done. Press ESC to exit.")
        while True:
            if event.getKeys([quit_key]):
                break
            core.wait(0.1)

    win.close(); core.quit()


def main():
    parser = argparse.ArgumentParser(description="Simplified Flanker task")
    parser.add_argument("--dry-run", action="store_true", help="No GUI; write CSV only")
    parser.add_argument("--no-gui", action="store_true", help="Force no GUI even if PsychoPy is available")
    args = parser.parse_args()

    cfg = load_json(os.path.join(HERE, "config.json"))

    # Participant info: prefer CLI args when provided
    parser.add_argument("--pid", type=str, help="Participant ID (defaults to 'test' if not provided)")
    parser.add_argument("--session", type=str, help="Session number (default '1')")
    parser.add_argument("--timepoint", type=str, help="Timepoint string (optional)")
    args = parser.parse_args()

    cfg = load_json(os.path.join(HERE, "config.json"))

    # If GUI is available and we're running with GUI, show a preloading dialog
    pid = args.pid
    session = args.session
    timepoint = args.timepoint
    try:
        import sys
        if _psychopy_available and not args.dry_run and not args.no_gui:
            # default values
            defaults = {
                "participant_id": pid or "test",
                "session": session or "1",
                "timepoint": timepoint or "",
            }
            try:
                dlg_info = {"participant_id": defaults["participant_id"], "session": defaults["session"], "timepoint": defaults["timepoint"]}
                d = gui.DlgFromDict(dictionary=dlg_info, title=cfg.get("task_name", "Experiment - Participant info"))
                if d.OK:
                    pid = dlg_info.get("participant_id", "test") or "test"
                    session = dlg_info.get("session", "1") or "1"
                    timepoint = dlg_info.get("timepoint", "") or ""
                else:
                    print("Participant cancelled dialog. Exiting.")
                    return
            except Exception:
                # If GUI dialog fails, fall back to CLI/TTY methods below
                pid = pid or "test"
                session = session or "1"
                timepoint = timepoint or ""
        else:
            # Determine participant info from CLI args or console when interactive
            if args.pid or args.session or args.timepoint:
                pid = args.pid or "test"
                session = args.session or "1"
                timepoint = args.timepoint or ""
            else:
                if sys.stdin and sys.stdin.isatty():
                    pid = input("Participant ID (leave blank for 'test'): ") or "test"
                    session = input("Session (default 1): ") or "1"
                    timepoint = input("Timepoint (optional): ") or ""
                else:
                    pid = "test"
                    session = "1"
                    timepoint = ""
    except Exception:
        pid = pid or "test"
        session = session or "1"
        timepoint = timepoint or ""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = os.path.join(HERE, "data")
    out_path = os.path.join(out_dir, f"flanker_{pid}_ses{session}_{ts}.csv")

    info = {"participant_id": pid, "session": session, "timepoint": timepoint}

    run_task(cfg, out_path, info, dry_run=args.dry_run, no_gui=args.no_gui)


if __name__ == "__main__":
    main()
