import os
import sys

# neuroweaver is the reused fleet/manager/eval package; it lives beside
# SynthMind rather than inside it (scaled_map.py inserts the same path).
sys.path.insert(0, os.path.expanduser("~/NeuroWeaver"))
