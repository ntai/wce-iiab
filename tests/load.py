"""Load ../wce-box, which has no .py ending, as a module."""
import importlib.machinery
import importlib.util
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "wce-box"


def load():
    sys.dont_write_bytecode = True
    loader = importlib.machinery.SourceFileLoader("wce_box", str(SCRIPT))
    module = importlib.util.module_from_spec(
        importlib.util.spec_from_loader("wce_box", loader))
    loader.exec_module(module)
    return module
