#!/usr/bin/env python
"""
Clean Flanker runner
- Simple trial flow based on run_flanker_simple.py
- Input/control patterns inspired by MaM_EAT_run.py (blocking waitKeys, timeStamped)
- Uses PsychoPy if available; supports `--dry-run` to only write CSV

Usage:
    python run_flanker_clean.py [--dry-run]

Response window: 3.0 seconds (fixed)
"""
from __future__ import annotations
import os, csv, json, argparse, random
from datetime import datetime
from typing import List, Dict, Any, Optional
import hashlib

HERE = os.path.dirname(os.path.abspath(__file__))

# Lazy import PsychoPy
_psychopy_available = False
visual = core = event = gui = None
try:
    from psychopy import visual, core, event, gui  # type: ignore
    _psychopy_available = True
except Exception:
    _psychopy_available = False

# Guarded hardware keyboard
hw_keyboard = None
try:
    if _psychopy_available:
        from psychopy.hardware import keyboard as hw_keyboard  # type: ignore
except Exception:
    hw_keyboard = None

# Try to reuse shuffle_with_max_run from workspace shuffle.py
try:
    from shuffle import shuffle_with_max_run
except Exception:
    def shuffle_with_max_run(trials, field: str, max_run: int, seed: Optional[int] = None):
        rng = random.Random(seed)
        rng.shuffle(trials)
        return trials

FIELDNAMES = [
    "participant_id","session","timepoint",
    "block_num","pair_id","mapping","letter_A","letter_B",
    "trial_in_block","global_trial",
    "congruency","stim","target","flanker",
    "correct_key","resp_first","rt_first","resp_final","rt_final","timeout",
    "t_flanker_onset","t_target_onset"
]

def read_csv(path: str) -> List[Dict[str, str]]:
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def correct_resp_name(target: str, flanker: str, left_key: str, right_key: str) -> str:
    # Case-insensitive same/different decision
    t = (target or "").strip().upper()
    f = (flanker or "").strip().upper()
    same = (f != "" and t == f)
    return left_key if same else right_key

def load_instructions(dirpath: str) -> List[str]:
    pages = []
    for name in ("page1.txt","page2.txt","page3.txt"):
        p = os.path.join(dirpath, name)
        try:
            with open(p, "r", encoding="utf-8") as fh:
                pages.append(fh.read())
        except Exception:
            pages.append("")
    return pages

def run_task(cfg: Dict[str, Any], out_path: str, info: Dict[str, str], dry_run: bool = False):
    # Timing values (from config.json if present)
    t = cfg.get("timing_s", {})
    blank = float(t.get("blank", 0.1))
    fix1 = float(t.get("fix1", 0.7))
    flank_only = float(t.get("flankers_only", 0.135))
    full = float(t.get("full_string", 0.265))
    fix2 = float(t.get("fix2", 0.6))
    resp_win = float(t.get("response_window", 3.0))
    fb = float(t.get("wrong_feedback", 0.5))
    break_after = int(t.get("break_after_block", 6))
    break_dur = float(t.get("break_duration", 120.0))

    keys_cfg = cfg.get("keys", {})
    left_key = keys_cfg.get("left", "s")
    right_key = keys_cfg.get("right", "d")
    start_key = keys_cfg.get("start", "space")
    quit_key = keys_cfg.get("quit", "escape")

    blocks = read_csv(os.path.join(HERE, "conditions", "blocks.csv"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    # ensure pair_id exists in function scope to avoid UnboundLocalError
    pair_id = None

    if dry_run or not _psychopy_available:
        # CSV-only dry run
        with open(out_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDNAMES)
            w.writeheader()
            gt = 0
            for b in blocks:
                pair_id = b["pair_id"]
                trials = read_csv(os.path.join(HERE, "conditions", f"trials_{pair_id}.csv"))
                for i, tr in enumerate(trials, start=1):
                    gt += 1
                    corr_key = correct_resp_name(tr.get("target",""), tr.get("flanker",""), left_key, right_key)
                    row = {k: "" for k in FIELDNAMES}
                    row.update({
                        "participant_id": info.get("participant_id",""),
                        "session": info.get("session",""),
                        "timepoint": info.get("timepoint",""),
                        "block_num": b.get("block_num",""),
                        "pair_id": pair_id,
                        "mapping": b.get("mapping",""),
                        "letter_A": b.get("letter_A",""),
                        "letter_B": b.get("letter_B",""),
                        "trial_in_block": i,
                        "global_trial": gt,
                        "congruency": tr.get("congruency",""),
                        "stim": tr.get("stim",""),
                        "target": tr.get("target",""),
                        "flanker": tr.get("flanker",""),
                        "correct_key": corr_key,
                    })
                    w.writerow(row)
        print(f"Dry-run complete. CSV: {out_path}")
        return

    # GUI path
    win = visual.Window(fullscr=bool(cfg.get("display", {}).get("fullscreen", False)), color=cfg.get("display", {}).get("bg_color", "black"), units="height")
    txt_color = cfg.get("display", {}).get("text_color", "white")
    font = cfg.get("display", {}).get("font", "Arial")
    h = float(cfg.get("display", {}).get("stim_height", 0.08))

    fixation = visual.TextStim(win, text="+", color=txt_color, height=h)
    stim = visual.TextStim(win, text="", color=txt_color, height=h)
    wrong = visual.TextStim(win, text="WRONG", color=txt_color, height=h*0.9)

    instr_pages = load_instructions(os.path.join(HERE, "instructions"))
    def show_text(text: str):
        msg = visual.TextStim(win, text=text, color=txt_color, height=h*0.5, wrapWidth=1.5)
        msg.draw(); win.flip()

    # instructions
    for p in instr_pages:
        show_text(p)
        event.clearEvents()
        event.waitKeys(keyList=[start_key, quit_key])

    # prepare optional hw keyboard instance
    kb = None
    try:
        if hw_keyboard is not None:
            kb = hw_keyboard.Keyboard()
    except Exception:
        kb = None

    trial_clock = core.Clock()
    # Debug: how many trials to print debug info for (0 disables)
    debug_log_remaining = int(cfg.get("debug", {}).get("log_trials", 5))
    debug_mismatch_remaining = int(cfg.get("debug", {}).get("mismatch_logs", 20))
    # Prepare mismatch debug log file path (use out_path if available)
    debug_log_path = out_path + ".mismatch.log"
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDNAMES)
        w.writeheader()
        global_trial = 0

        # --- Practice block ---
        practice_path = os.path.join(HERE, "conditions", "trials_practice.csv")
        if os.path.exists(practice_path):
            practice_trials = read_csv(practice_path)
            random.shuffle(practice_trials)
            show_text("Practice block: You'll see a mix of trials. Press SPACE to begin practice.")
            event.clearEvents(); event.waitKeys(keyList=[start_key, quit_key])
            for i, tr in enumerate(practice_trials, start=1):
                stim_str = tr.get("stim","")
                target = tr.get("target","")
                flanker = tr.get("flanker","")
                congr = tr.get("congruency", "")
                corr_key = correct_resp_name(target, flanker, left_key, right_key)

                # trial sequence (same timing)
                win.flip(); core.wait(blank)
                fixation.draw(); win.flip(); core.wait(fix1)
                flankers_only_text = stim_str[:7] + " " + stim_str[8:]
                stim.text = flankers_only_text; stim.draw(); win.flip(); trial_clock.reset(); t_flanker_onset = trial_clock.getTime(); core.wait(flank_only)
                stim.text = stim_str; stim.draw(); win.flip(); t_target_onset = trial_clock.getTime(); core.wait(full)
                fixation.draw(); win.flip(); core.wait(fix2)

                prompt = visual.TextStim(win, text="Respond now", color=txt_color, height=h*0.6)
                event.clearEvents()
                prompt.draw(); win.flip(); t_resp_onset = trial_clock.getTime()
                keys_raw = event.waitKeys(maxWait=resp_win, keyList=[left_key, right_key, quit_key], timeStamped=trial_clock)
                # Build normalized entries for debugging like main trials
                normalized = []
                resp_first = ""; rt_first = ""; resp_final = ""; rt_final = ""; timeout = 0
                if keys_raw:
                    for entry in keys_raw:
                        if isinstance(entry, (list, tuple)) and len(entry) >= 2:
                            k, t = entry[0], entry[1]
                        elif hasattr(entry, 'key'):
                            k = getattr(entry, 'key'); t = getattr(entry, 'rt', None)
                        else:
                            k = str(entry); t = None
                        if t is not None:
                            try:
                                rt_rel = float(t) - float(t_resp_onset)
                            except Exception:
                                rt_rel = None
                        else:
                            rt_rel = None
                        normalized.append((k, rt_rel))
                if not keys_raw:
                    timeout = 1
                else:
                    for entry in keys_raw:
                        if isinstance(entry, (list, tuple)) and len(entry) >= 2:
                            k, t = entry[0], entry[1]
                        elif hasattr(entry, 'key'):
                            k = getattr(entry, 'key'); t = getattr(entry, 'rt', None)
                        else:
                            k = str(entry); t = None
                        if k == quit_key:
                            win.close(); core.quit()
                        kn = (k or "").strip().lower()
                        if kn not in (left_key.lower(), right_key.lower()):
                            continue
                        if t is not None:
                            try:
                                rt = float(t) - float(t_resp_onset)
                            except Exception:
                                rt = None
                        else:
                            rt = None
                        if resp_first == "":
                            resp_first, rt_first = kn, rt
                        resp_final, rt_final = kn, rt

                corr_lower = (corr_key or "").strip().lower()
                correct_final = 0 if (resp_final == "" or resp_final not in (left_key.lower(), right_key.lower())) else (1 if resp_final == corr_lower else 0)
                if (not timeout) and (correct_final == 0) and debug_mismatch_remaining > 0:
                    entry = {
                        "global_trial": global_trial,
                        "pair_id": pair_id,
                        "stim": stim_str,
                        "target": target,
                        "flanker": flanker,
                        "corr_key": corr_key,
                        "resp_first": resp_first,
                        "rt_first": rt_first,
                        "resp_final": resp_final,
                        "rt_final": rt_final,
                        "normalized": normalized,
                    }
                    try:
                        print("MISMATCH DBG:", entry)
                    except Exception:
                        pass
                    try:
                        with open(debug_log_path, "a", encoding="utf-8") as dbg:
                            dbg.write(json.dumps(entry) + "\n")
                    except Exception:
                        pass
                    debug_mismatch_remaining -= 1
                if timeout or (correct_final == 0):
                    wrong.draw(); win.flip(); core.wait(fb)

                # write practice row
                prow = {k: "" for k in FIELDNAMES}
                prow.update({
                    "participant_id": info.get("participant_id",""),
                    "session": info.get("session",""),
                    "timepoint": info.get("timepoint",""),
                    "block_num": 0,
                    "pair_id": "practice",
                    "mapping": "",
                    "letter_A": "",
                    "letter_B": "",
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
                    "timeout": timeout,
                    "t_flanker_onset": t_flanker_onset,
                    "t_target_onset": t_target_onset,
                })
                w.writerow(prow); f.flush()
            show_text("Practice complete. Press SPACE to begin the real task.")
            event.clearEvents(); event.waitKeys(keyList=[start_key, quit_key])

        for b in blocks:
            block_num = int(b.get("block_num", 0))
            pair_id = b.get("pair_id")
            show_text(f"Block {block_num}\n\nS = SAME    D = DIFFERENT\n\nPress {start_key.upper()} to start")
            event.clearEvents(); event.waitKeys(keyList=[start_key, quit_key])

            trials = read_csv(os.path.join(HERE, "conditions", f"trials_{pair_id}.csv"))
            # Seeded shuffle to provide perceived randomization but fixed order per participant
            try:
                sid = info.get("participant_id", "")
                seed = int(hashlib.sha256(sid.encode()).hexdigest(), 16) % (2**32) if sid else None
            except Exception:
                seed = None
            max_run = int(cfg.get("design", {}).get("max_same_congruency_in_a_row", 3))
            trials = shuffle_with_max_run(trials, field="congruency", max_run=max_run, seed=seed)
            for i, tr in enumerate(trials, start=1):
                global_trial += 1
                stim_str = tr.get("stim","")
                target = tr.get("target","")
                flanker = tr.get("flanker","")
                congr = tr.get("congruency","")
                corr_key = correct_resp_name(target, flanker, left_key, right_key)

                # trial sequence
                win.flip(); core.wait(blank)
                fixation.draw(); win.flip(); core.wait(fix1)
                # flankers only
                flankers_only_text = stim_str[:7] + " " + stim_str[8:]
                stim.text = flankers_only_text; stim.draw(); win.flip(); trial_clock.reset(); t_flanker_onset = trial_clock.getTime(); core.wait(flank_only)
                # full string
                stim.text = stim_str; stim.draw(); win.flip(); t_target_onset = trial_clock.getTime(); core.wait(full)
                # fixation
                fixation.draw(); win.flip(); core.wait(fix2)

                # prompt and collect response (3s window)
                prompt = visual.TextStim(win, text="Respond now", color=txt_color, height=h*0.6)
                event.clearEvents()
                prompt.draw(); win.flip(); t_resp_onset = trial_clock.getTime()
                keys_raw = None
                try:
                    # Use PsychoPy event.waitKeys consistently (avoid hardware Keyboard differences)
                    keys_raw = event.waitKeys(maxWait=resp_win, keyList=[left_key, right_key, quit_key], timeStamped=trial_clock)
                except Exception:
                    keys_raw = event.getKeys(timeStamped=trial_clock)

                # Build normalized entries for debugging: (key, rt_relative)
                normalized = []
                if keys_raw:
                    for entry in keys_raw:
                        if isinstance(entry, (list, tuple)) and len(entry) >= 2:
                            k, t = entry[0], entry[1]
                        elif hasattr(entry, 'key'):
                            k = getattr(entry, 'key')
                            t = getattr(entry, 'rt', None)
                        else:
                            k = str(entry); t = None
                        if t is not None:
                            try:
                                rt_rel = float(t) - float(t_resp_onset)
                            except Exception:
                                rt_rel = None
                        else:
                            rt_rel = None
                        normalized.append((k, rt_rel))

                if debug_log_remaining > 0:
                    try:
                        print(f"DBG trial {global_trial}: t_resp_onset={t_resp_onset:.4f}, raw={keys_raw}, normalized={normalized}, corr_key={corr_key}")
                    except Exception:
                        pass
                    debug_log_remaining -= 1

                resp_first = ""; rt_first = ""; resp_final = ""; rt_final = ""; timeout = 0
                if not keys_raw:
                    timeout = 1
                else:
                    # take first valid and last valid
                    for entry in keys_raw:
                        if isinstance(entry, (list, tuple)) and len(entry) >= 2:
                            k, t = entry[0], entry[1]
                        elif hasattr(entry, 'key'):
                            k = getattr(entry, 'key')
                            t = getattr(entry, 'rt', None)
                        else:
                            k = str(entry); t = None
                        if k == quit_key:
                            win.close(); core.quit()
                        kn = (k or "").strip().lower()
                        if kn not in (left_key.lower(), right_key.lower()):
                            continue
                        # convert timestamp to RT relative to prompt if present
                        if t is not None:
                            try:
                                rt = float(t) - float(t_resp_onset)
                            except Exception:
                                rt = None
                        else:
                            rt = None
                        if resp_first == "":
                            resp_first, rt_first = kn, rt
                        resp_final, rt_final = kn, rt

                corr_lower = (corr_key or "").strip().lower()
                correct_final = 0 if (resp_final == "" or resp_final not in (left_key.lower(), right_key.lower())) else (1 if resp_final == corr_lower else 0)
                if timeout or (correct_final == 0):
                    wrong.draw(); win.flip(); core.wait(fb)

                row = {k: "" for k in FIELDNAMES}
                row.update({
                    "participant_id": info.get("participant_id",""),
                    "session": info.get("session",""),
                    "timepoint": info.get("timepoint",""),
                    "block_num": block_num,
                    "pair_id": pair_id,
                    "mapping": b.get("mapping",""),
                    "letter_A": b.get("letter_A",""),
                    "letter_B": b.get("letter_B",""),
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
                    "timeout": timeout,
                    "t_flanker_onset": t_flanker_onset,
                    "t_target_onset": t_target_onset,
                })
                w.writerow(row); f.flush()

        show_text("Done. Press ESC to exit.")
        while True:
            if event.getKeys([quit_key]):
                break
            core.wait(0.1)

    win.close(); core.quit()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    cfg = { }
    try:
        cfg = json.load(open(os.path.join(HERE, "config.json"), "r", encoding="utf-8"))
    except Exception:
        cfg = {}

    pid = "test"
    session = "1"
    timepoint = ""
    # If PsychoPy GUI is available, prefer a dialog; otherwise try console input when interactive
    try:
        if _psychopy_available and not args.dry_run:
            dlg_info = {"participant_id": pid, "session": session, "timepoint": timepoint}
            try:
                d = gui.DlgFromDict(dictionary=dlg_info, title=cfg.get("task_name", "Flanker"))
                if d.OK:
                    pid = dlg_info.get("participant_id", "test") or "test"
                    session = dlg_info.get("session", "1") or "1"
                    timepoint = dlg_info.get("timepoint", "") or ""
                else:
                    print("Participant cancelled dialog; exiting.")
                    return
            except Exception:
                # Fall back to console below
                pass
        # If dialog not used, try console input only if stdin is interactive
        import sys
        if (not _psychopy_available) or (args.dry_run) or (not (_psychopy_available and not args.dry_run)):
            if sys.stdin and sys.stdin.isatty():
                try:
                    pid = input("Participant ID (leave blank for 'test'): ") or "test"
                    session = input("Session (default 1): ") or "1"
                    timepoint = input("Timepoint (optional): ") or ""
                except EOFError:
                    # Running under pythonw or non-interactive environment; keep defaults
                    pass
    except Exception:
        # Ensure we always have defaults on any error
        pid = pid or "test"
        session = session or "1"
        timepoint = timepoint or ""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = os.path.join(HERE, "data")
    out_path = os.path.join(out_dir, f"flanker_{pid}_ses{session}_{ts}.csv")

    info = {"participant_id": pid, "session": session, "timepoint": timepoint}
    run_task(cfg, out_path, info, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
