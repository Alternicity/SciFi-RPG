#GUI.viewmodels.sublocation_viewmodel.py
from dataclasses import dataclass
from ambience.ambience_and_psy_utils import compute_location_ambience


@dataclass
class SublocationViewModel:
    name: str
    region: str | None
    description: str | None
    visible: bool
    accessible: bool
    accessible_roles: list[str]
    ambience: dict[str, float]   #pre-formatted
    raw: object  # optional reference to Sublocation
    """ This is the only thing UI consumes.
    both panels render the same model (though this must change for the right panel/inspector)
    no Tkinter logic leaks into game logic
    formatting rules live in one place """

#utility functions

""" SublocationViewModel
"What is this sublocation and what does the observer perceive there?"
"""
def build_sublocation_viewmodel(observer, sublocation) -> SublocationViewModel:
    raw = compute_location_ambience(sublocation, observer)
    print("STORED ambience:", sublocation.ambience)
    print("COMPUTED ambience:", raw.vibes)
    return SublocationViewModel(
        name=sublocation.name,
        region = getattr(sublocation.region, "name", None),
        description = sublocation.description,
        visible=...,
        accessible=...,
        accessible_roles=list(getattr(sublocation, "accessible_roles", [])),
        ambience=dict(raw.vibes),
        raw=sublocation,
    )


def format_ambience(ambience: dict[str, float]) -> list[tuple[str, str]]:
    """Returns list of (label, value) pairs for any renderer to use."""
    return [(vibe, f"{power:.2f}") for vibe, power in ambience.items()]



"""Percept tree
"How are these percepts related hierarchically?" """

def get_sublocation_percepts(observer, sublocation):

    rows = []

    for percept in observer.percepts.values():

        data = percept["data"]

        if data.get("sublocation") != sublocation.name:
            continue

        rows.append(percept)

    return rows



def get_sublocation_ambience(observer):#proposed prototype solution
    perceived = getattr(observer, "perceived_ambience", None)
    if perceived:
        for vibe, power in perceived.items():
            sections.append(InspectorSection(#sections marked not defined.
                #here the code does not create sections. get_sublocation_percepts() feeds the center panel
                #InspectorSection is also marked not defined here
                label=f"Ambience: {vibe}",
                value=f"{power:.2f}",
            ))
            
            """ OR
            summary = ", ".join(f"{v}: {p:.2f}" for v, p in perceived.items())
            sections.append(InspectorSection(label="Ambience", value=summary)) """




"""Eventually the GUI should look like

Simulation
↓
Observation
        ↓
Percepts
        ↓
ViewModel
        ↓
GUI

not

Simulation
        ↘
Observation
        ↘
Inspector """

"""Eventually:
PlaceViewModel
↑
│
LocationViewModel

SublocationViewModel
"""


"""Simulation
        ↓
        place_object()
        ↓
        Object metadata
        ↓
        ObservationComponent
        ↓
        observer.percepts
        ↓
        ViewModel
        ↓
        Sublocation Inspector"""


    