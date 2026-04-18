# io.py
from __future__ import annotations
from typing import Dict, Any, Optional

class IOBackend:
    """
    Placeholder for TTL/trigger I/O.
    Implement a backend with methods:
      - send(code: int)
      - close()
    """
    def __init__(self, cfg: Dict[str, Any]):
        self.cfg = cfg
    def send(self, code: int):
        pass
    def close(self):
        pass

def make_io(cfg: Dict[str, Any]) -> IOBackend:
    # Later: select backend based on cfg["io"]["backend"]
    return IOBackend(cfg)
