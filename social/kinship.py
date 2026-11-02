#social.kinship.py
from base.character import Character

# social/kinship.py
def assign_parent_links(family, *, min_parent_age=18, min_gap=16) -> None:
    """
    Populate parents/children within a Family, idempotently.
    Assumes `assign_ages` has run.

    Heuristic:
      - Pick the two oldest members as the founder pair if they're both adults
        and their ages are close enough to be a plausible couple (<= 15 yrs gap).
      - Every other member younger than the younger founder by >= min_gap
        becomes their child.
      - Members within min_gap of a founder's age but older than the youngest
        child remain unparented (siblings of founders / cousins / etc.).
      - Refuses to touch families where any member already has parents set.
    """
    members = [m for m in family.members if getattr(m, "alive", True)]
    if len(members) < 2:
        return
    if any(m.parents for m in members):
        return  # already seeded

    members.sort(key=lambda m: m.age, reverse=True)
    eldest, second = members[0], members[1]

    # Founders must both be adults and roughly generation-matched.
    if eldest.age < min_parent_age or abs(eldest.age - second.age) > 15:
        return

    founders = [eldest, second]
    family.founders = founders

    youngest_founder_age = min(f.age for f in founders)
    for m in members[2:]:
        if youngest_founder_age - m.age >= min_gap:
            for f in founders:
                _link_parent(f, m)


def _link_parent(parent, child):
    if parent not in child.parents:
        child.parents.append(parent)
    if child not in parent.children:
        parent.children.append(child)


def generation_of(char, family=None, _seen=None) -> int:
    """
    Depth in the family tree relative to a founder generation.
    Founders (no parents, or no parents in this family) => 0.
    Children of founders => 1, etc.
    Cycle-safe.
    """
    if _seen is None:
        _seen = set()
    if char in _seen:               # malformed data (cycles) — treat as root
        return 0
    _seen.add(char)

    parents = char.parents
    if family is not None:
        parents = [p for p in parents if getattr(p, "family", None) is family]

    if not parents:
        return 0
    return 1 + min(generation_of(p, family, _seen) for p in parents)

#new functions here will be
#generation_of, siblings_of, grandparents_of, children_of, uncle_aunt_of etc

def children_of(char) -> list["Character"]:
    return list(char.children)

def parents_of(char) -> list["Character"]:
    return list(char.parents)

def siblings_of(char) -> list["Character"]:
    """Full siblings (share at least one parent). Excludes self."""
    out = {}
    for p in char.parents:
        for c in p.children:
            if c is not char:
                out[c] = None  # ordered set
    return list(out)

def grandparents_of(char) -> list["Character"]:
    out = {}
    for p in char.parents:
        for gp in p.parents:
            out[gp] = None
    return list(out)

def uncles_aunts_of(char) -> list["Character"]:
    """Siblings of char's parents, excluding the parents themselves."""
    parent_set = set(char.parents)
    out = {}
    for p in char.parents:
        for sib in siblings_of(p):
            if sib not in parent_set:
                out[sib] = None
    return list(out)