#narrative.narrative_utils.py
from narrative.vectors import NarrativeVector, NarrativeAxis

#If a consumer writes v[2] > 0 meaning "self-oriented," the reader of that code has to open vectors.py to know what 2 means. 
# helper:

def axis(v: NarrativeVector, name: NarrativeAxis) -> float:
    return v[{"conflict": 0, "consolidation": 1, "self": 2, "truth": 3}[name]]



