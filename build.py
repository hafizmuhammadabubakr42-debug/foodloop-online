"""Build the FoodLoop C++17 DSA engine for Vercel deployment."""
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "cpp" / "foodloop_engine.cpp"
OUTPUT = ROOT / "foodloop_engine"

compiler = shutil.which("g++")
if not compiler:
    print("ERROR: g++ is required to build the FoodLoop C++17 DSA engine.", file=sys.stderr)
    sys.exit(1)

result = subprocess.run(
    [compiler, "-std=c++17", "-O2", "-pipe", str(SOURCE), "-o", str(OUTPUT)],
    cwd=ROOT,
    text=True,
    capture_output=True,
)
if result.returncode:
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    sys.exit(result.returncode)

OUTPUT.chmod(0o755)
print("FoodLoop C++17 DSA engine built successfully.")
