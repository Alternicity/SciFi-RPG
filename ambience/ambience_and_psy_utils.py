#ambience.ambience_and_psy_utils.py
from ambience.ambience import Ambience

def compute_raw_location_ambience(location):#observer not actually accessed
    """Raw vibes from objects in the location. No observer filtering."""
    total = Ambience()

    for obj in location.items.objects_present:   # canonical, no fallback
        if not hasattr(obj, "modulated_ambience"):
            continue
        try:
            total.blend(Ambience(obj.modulated_ambience()))
        except AttributeError as e:
            print(f"WARNING: {type(obj).__name__} modulated_ambience failed: {e}")
            continue

    total.blend(getattr(location, "ambience", Ambience()))
    return total


def compute_location_ambience(location, observer):
    """Observer-filtered ambience for one character."""
    return compute_raw_location_ambience(location).absorb(observer)