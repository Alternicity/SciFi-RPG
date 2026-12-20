#narrative.vectors.py
#Old, speculative scalar field code
from typing import TypeAlias
#Define a vector space for narratives:

#Each ambience scalar gets mapped to one or more axes

#Map each vibe to a Direction
NarrativeVector: TypeAlias = tuple[float, float, float, float]#The TypeAlias gives me one place to change if I ever go 5-D+

"""4-D narrative vector. Axes in order:
    0. Conflict (+) vs Harmony (-)
    1. Consolidation (+) vs Exploration (-)
    2. Self (+) vs Other (-)
    3. Truth (+) vs Illusion (-)
Signed components; non-negative emissions (VIBE_VECTORS entries may be negative).
"""

#See also: axis()
#If a consumer writes v[2] > 0 meaning "self-oriented," the reader of that code has to open
#  vectors.py to know what 2 means. 
#the moment a consumer indexes by magic number, that's the moment the axis names become code

""" If you ever need the names programmatically (a UI that labels axes, a chart legend), then promote to
NarrativeAxis = Literal["conflict", "consolidation", "self", "truth"] + dict[NarrativeAxis, float] 
or a NamedTuple. But not before there's a consumer. """

"""tuple[float, float, float, float] with a TypeAlias — not a class. 
 A class would mean you allocate an object, define __add__, __mul__, __iter__, all of it.
 You have no consumer that needs methods on the vector — it's a data blob that gets zipped and summed. 
 A plain tuple is correct. """

""" If a consumer later wants vector_a + vector_b as a method, then promote to a NamedTuple or dataclass — 
but not now. "A plain tuple is the right abstraction when you don't yet know what operations it needs." 
The TypeAlias gives you the name for free; the tuple gives you zero-cost, immutable, iterable, zip-able. """
    
VIBE_VECTORS: dict[str, NarrativeVector] = {#It was in the file, I needed to move it above VIBE_VECTORS
    "peace":            (-1,  1,  0,  1),
    "order":            ( 0,  1,  1,  1),
    "clarity":          ( 0,  1,  0,  1),
    "social":           ( 0,  0,  1,  0),

    "chaos":            ( 1, -1,  0, -1),
    "danger":           ( 1, -1,  0, -1),
    "safety":           (-1,  1,  0,  1),
    "mystery":          ( 0, 1, 0, -1),# tunable
    "honor":            (0, 1, 0, 1),#pro-Consolidation, pro-Truth" — a disciplined ancestral blade stabilizes
    "irresponsibility": ( 0, 1, 0, -1),#no direction yet
    "neglect":          ( 0, 1, 0, -1),

}
#"channels absent from this map contribute to perception and dominant_vibes but not to narrative_vector."
#aesthetic, earth, rootedness, power, organization, knowledge

#vector-valued scalar field
""" Should all values be positive? No. The negative components are the point. 
peace: (-1, 1, 0, 1) means "pushes against Conflict" — the -1 is what distinguishes "anti-Conflict" 
from "pro-Consolidation." Shifting to all-positive (adding 1) would turn "doesn't affect Conflict" 
into "pushes toward Conflict," which is wrong. Keep the signed components. 
Signed vectors + non-negative emissions (the base_ambience dicts) gives you "the room's pull is signed,"
" but you never emit 'anti-peace' directly" — that's the discipline that keeps the field legible. """

#These tuples are vector coodinates in a narrative space


def ambience_to_vector(ambience: dict[str, float]) -> NarrativeVector:
    v = [0.0, 0.0, 0.0, 0.0]
    for vibe, mag in ambience.items():
        vec = VIBE_VECTORS.get(vibe)
        if vec is None:
            continue
        for i in range(4):
            v[i] += vec[i] * mag
    return (v[0], v[1], v[2], v[3])
#Return literal (v[0], v[1], v[2], v[3]), not tuple(v). The latter is tuple[float, ...] to a type checker,
#  which won't satisfy the pinned alias. The literal forces the length.


""" The concept of a vector space is purely algebraic and need not have
any geometric representation at all
John Derbyshire """

""" Vector influences npc.motivations. Exploration, fun etc.
npcs could dream in terms of these forces, with imagined scenarios or random elements or buffs/debuffs.

Emergent plot happens when changes in ambience naturally ripple into decision vectors, creating story without
explicit scripting. """