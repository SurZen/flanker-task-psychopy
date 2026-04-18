# input_device.py
from __future__ import annotations
from dataclasses import dataclass
from typing import List
from psychopy import core, event
from psychopy.hardware import keyboard

@dataclass
class RespEvent:
    name: str
    rt: float

class InputDevice:
    """
    Keyboard-based input using psychopy.hardware.keyboard.Keyboard (better timing and more reliable on macOS).
    Currently supports:
      - left arrow
      - right arrow
      - escape (quit)
      - space (start/continue screens)
    Extension point: replace this class with a Chronos/HID/joystick implementation later.
    """
    def __init__(self, left_key: str, right_key: str, start_key: str, quit_key: str):
        self.left_key = left_key
        self.right_key = right_key
        self.start_key = start_key
        self.quit_key = quit_key
        self.kb = keyboard.Keyboard()

    def clear(self):
        event.clearEvents()
        self.kb.clearEvents()

    def reset_clock(self):
        # Resets the internal clock used for RTs (relative to last reset)
        try:
            self.kb.clock.reset()
        except Exception:
            pass

    def poll(self, key_list: List[str]):
        # Return list of keys pressed since last poll; keys have .name and .rt
        return self.kb.getKeys(keyList=key_list, waitRelease=False, clear=False)
