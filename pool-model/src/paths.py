"""Where the model's saved inputs live. Everything is relative to the pool-model folder,
so the scripts work from any computer that has the repository."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
RAW = DATA / 'raw'
DESK = DATA / 'desk'
WORK = ROOT / 'work'          # scratch outputs (pickles); not committed
WORK.mkdir(exist_ok=True)
# Private pool pages (standings / everyone's picks) are never committed.
# Save them to this folder on your own computer if you want to rebuild data/field_*.npz.
PRIVATE = ROOT / 'private'
