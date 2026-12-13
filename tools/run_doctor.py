"""Run the skill's doctor.py with these args, so a check needs no shell to expand "$(python tools/skill.py)"."""
import os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skill import SCRIPTS

sys.exit(subprocess.run([sys.executable, "-X", "utf8", os.path.join(SCRIPTS, "doctor.py"), *sys.argv[1:]]).returncode)
