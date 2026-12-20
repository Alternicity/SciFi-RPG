#world.scenarios.setup_tc_Luna_helpers.py
from location.locations import LunaSanctum
from create.create_game_state import get_game_state
gs = get_game_state()

#Use to defend against someone reordering apply_scenarios and calling create_Luna before create_LunaSanctum
def get_luna_sanctum():#not used currently
    
    sanctum = gs.test_world.get("luna_sanctum")
    if sanctum is not None:
        return sanctum
    park = gs.test_world.get("park")
    if park is not None:
        for sub in getattr(park, "sublocations", []):
            if isinstance(sub, LunaSanctum):
                return sub
    return None

#then use:
""" LS = get_luna_sanctum()
if LS is None:
    raise RuntimeError("create_LunaSanctum() must run before create_Luna()")
location = LS """


