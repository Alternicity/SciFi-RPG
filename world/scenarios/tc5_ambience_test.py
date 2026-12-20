#world.scenarios.tc5_ambience_test.py

"""Standalone TC5 ambience psy-filter verification.
Run: python -m world.scenarios.tc5_ambience_test
"""
from ambience.ambience_and_psy_utils import compute_raw_location_ambience
from world.scenarios.setup_tc5_helpers import get_test_library, get_reading_room
from world.scenarios.tc5_data import TC5_READERS
from create.create_game_state import get_game_state
gs = get_game_state()
all_characters = gs.all_characters

def run_tc5_ambience_test(all_characters):
    library = get_test_library()
    reading_room = get_reading_room(library)
    if reading_room is None:
        print("[TC5-AMB] No Reading Room; aborting.")
        return False

    by_role = {getattr(c, "scenario_role", None): c for c in all_characters}
    observers = [by_role[role] for role, _, _ in TC5_READERS if role in by_role]

    raw = compute_raw_location_ambience(reading_room)
    print(f"\n[TC5-AMB] Room: {reading_room.name} ({library.name})")
    print(f"[TC5-AMB] RAW vibes: {raw.vibes}")

    results = {}
    for npc in observers:
        perceived = raw.absorb(npc)
        role = getattr(npc, "scenario_role", npc.name)
        results[role] = perceived.vibes
        print(f"[TC5-AMB] {role:<16} ({npc.name:<16}) psy={npc.psy:<2} perceived={perceived.vibes}")

    dull = results.get("DullReader", {})
    psy  = results.get("PsyReader", {})
    differ = dull != psy
    print(f"\n[TC5-AMB] DullReader vs PsyReader differ? {differ}")
    if not differ:
        print("[TC5-AMB] FAIL — get_ambience_filter may be a constant stub. Inspect it.")

    assert_all = ["DullReader","AverageReader","SharpReader","BrilliantReader","PsyReader"]
    chain = [results[r]["contemplation"] for r in assert_all]
    monotonic = all(a < b for a, b in zip(chain, chain[1:]))
    print(f"[TC5-AMB] monotonic in psy (contemplation)? {monotonic}")
    return differ


if __name__ == "__main__":
    from world.scenarios.apply_scenarios import select_test_world
    
    run_tc5_ambience_test(all_characters)