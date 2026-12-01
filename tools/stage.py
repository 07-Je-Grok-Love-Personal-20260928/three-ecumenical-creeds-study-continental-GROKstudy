"""Copy the current static build to a clean, new release directory."""
import argparse
from pathlib import Path
from shutil import copy2, copytree

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("destination", type=Path)
destination = parser.parse_args().destination
root = Path(__file__).resolve().parents[1]
destination.mkdir(parents=True, exist_ok=False)
for page in root.glob("*.html"):
    copy2(page, destination / page.name)
copytree(root / "assets", destination / "assets")
