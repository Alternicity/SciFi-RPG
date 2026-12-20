#ambience.ambience.py 
from dataclasses import dataclass, field
from collections import defaultdict
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from characters import Character
    from objects.InWorldObjects import ObjectInWorld

#vibes are floats; npc stats are ints; filters return floats
@dataclass
class Ambience:#Ambience dataclass is the vector at one point
    vibes: dict[str, float] = field(default_factory=dict)#Each "vibe" is one scalar channel.

    def absorb(self, character):#the observer-frame transform
            return Ambience({
                vibe: power * character.get_ambience_filter(vibe)
                for vibe, power in self.vibes.items()
            })

    def blend(self, other: "Ambience"):
        for k, v in other.vibes.items():
            self.vibes[k] = self.vibes.get(k, 0) + v

    @staticmethod
    def from_objects(objects: list["ObjectInWorld"]) -> "Ambience":
        total = defaultdict(float)
        for obj in objects:
            if hasattr(obj, "modulated_ambience"):
                modulated = obj.modulated_ambience()
                for k, v in modulated.items():
                    total[k] += v
        return Ambience(dict(total))

    
""" Example Usage in a Location Class
In your Location or Sublocation, add:

def update_ambience(self):
    self.ambience = Ambience.from_objects(self.objects_present) """

""" Call this during:
Location setup
Whenever objects are added/removed
Tick start
 """

""" This allows:
Passive narrative emergence
Psy-based sensitivity
Symbolic design of locations """

""" Ambience is a sample of a discrete vector-valued scalar field over locations 
(channels = vibes, sources = objects + location.ambience). compute_raw_location_ambience
is the sampling operator; Ambience.absorb is the per-observer gain transform; 
AmbientSceneMemory is the temporal integral. ambience_to_vector is a fixed linear compression into R⁴,
lossy by design — treat dominant_vibes as ground truth. """

""" all ambience arithmetic should be in one number domain. Right now get_ambience_filter returns
 base * preferences.get(vibe, 1.0) where base is a Python float (because 1.5, 0.5 are floats),
so the product is always a float. Good. If you ever wrote base = 1 (int) and multiplied, you'd
get int truncation in power * filter. So the rule is: stat → int, intensity → float, and any 
function that produces an intensity returns a float even when the value is integral (write 1.0, not 1) """

""" For the ambience system specifically, the invariants are:

    Every emitter implements get_ambient_effect() returning dict[str, float] — no exceptions, no other names. A future motivation driver can call modulated_ambience() on any object and get a well-typed dict.

    Every consumer reads modulated_ambience() or Ambience — never base_ambience directly. base_ambience is an implementation detail of the emitter.

    compute_raw_location_ambience(location) is the only entry point for "what does this room emit," and it walks the object graph (once you fix the container/surface gap).

    narrative_vector is the only compression — anything that wants "what does this room mean" reads narrative_vector, not the raw vibes.

    dominant_vibes is the ground truth for "what has this character actually felt here" — narrative_vector is derived, lossy. """