"""pytest runs this before the tests. It lets them import board.py, pieces.py and the rest from the vision folder."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
