"""Bridge between Streamlit (Python) and the C++ OOP backend.

The C++ program is compiled once (automatically, if g++/clang++ is found)
and called as a command-line tool that prints JSON.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "backend"
EXE = BACKEND / "build" / ("e20_backend.exe" if sys.platform.startswith("win") else "e20_backend")
DATA = ROOT / "data" / "vehicles.csv"


class BackendError(RuntimeError):
    pass


class Backend:
    def __init__(self):
        self.build_if_needed()

    @staticmethod
    def build_if_needed(force: bool = False):
        src = [BACKEND / "src" / "main.cpp", *(BACKEND / "include").glob("*.hpp")]
        stale = EXE.exists() and any(p.stat().st_mtime > EXE.stat().st_mtime for p in src)
        if EXE.exists() and not force and not stale:
            return
        compiler = shutil.which("g++") or shutil.which("clang++")
        if not compiler:
            raise BackendError(
                "No C++ compiler found. Install g++ (Linux: `sudo apt install g++`, "
                "macOS: `xcode-select --install`, Windows: MinGW-w64 / MSYS2) and restart."
            )
        EXE.parent.mkdir(parents=True, exist_ok=True)
        cmd = [compiler, "-std=c++11", "-O2", f"-I{BACKEND / 'include'}", str(BACKEND / "src" / "main.cpp"), "-o", str(EXE)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise BackendError("C++ build failed:\n" + res.stderr)

    def call(self, command: str, **kwargs):
        args = [str(EXE), command, f"data={DATA}"]
        args += [f"{k}={v}" for k, v in kwargs.items() if v is not None]
        res = subprocess.run(args, capture_output=True, text=True, timeout=30)
        try:
            out = json.loads(res.stdout)
        except json.JSONDecodeError:
            raise BackendError(f"Backend returned invalid output: {res.stdout[:200]} {res.stderr[:200]}")
        if isinstance(out, dict) and "error" in out:
            raise BackendError(out["error"])
        return out
