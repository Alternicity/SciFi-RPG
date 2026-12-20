# simulate_day.py
import random
from location.locations import Shop
from create.create_game_state import get_game_state
from ai.ai_utility import UtilityAI #not currently accessed
from ai.behaviour_roles import role
from events import Robbery
from characterActions import execute_action #not currently accessed
from summary_utils import format_location
from display.display import display_region_knowledge_summary, display_percepts_table, summarize_npc_turns, display_civ_worker, display_civ_waitress, display_civ_liberty, display_npc_vitals, summarize_action
from memory.memory_entry import RegionKnowledge
from memory.social.social_memory import SocialMemory
from memory.ambience_utils import update_ambient_scene_memory
from character_thought import Thought
from ambience.ambience_and_psy_utils import compute_raw_location_ambience
from debug_utils import debug_print
from base.character import Character
from employment.employment import update_employee_presence
from economy.infrastructure import update_infrastructure

def simulate_hours(all_characters, num_ticks=1, debug_character=None):#current tick granularity
    game_state = get_game_state()
    all_regions = game_state.all_regions
    all_locations = game_state.all_locations
    day = game_state.day

    for _ in range(num_ticks):
        game_state.advance_hour()
        update_infrastructure()
        debug_print(None, f"[TIME] Hour {game_state.hour}, Day {game_state.day}", category="tick")
        #debug_print(None, summarize_npc_turns(all_characters), category="tick")

        # Each hour:
        for region in all_regions:
            for npc in region.characters_there:
                
                #tmp print
                from location.locations import Cafe
                # --- WORLD STATE CHECK (diagnostic) ---
                if npc.location and isinstance(npc.location, Cafe):#using Cafe here is very specific, and will not generalize
                    loc = npc.location

                #npc._observed_this_tick = False
                begin_npc_turn(npc)
                update_employee_presence(npc, game_state.hour)
                if npc.is_player:
                    continue
                
                # OBSERVE
                npc.observe(region=region, location=npc.location)

                gs = get_game_state()
                
                if gs.day == 1 and gs.hour == 1:
                    if npc in gs.debug_npcs.values():
                        if npc not in gs.debug_vitals_displayed:
                            display_npc_vitals(npc)
                            gs.debug_vitals_displayed.add(npc)
                            
                """ # EFFECTS
                for effect in npc.effects[:]:#iterates over a copy, allows removal inside loop
                    effect.on_tick(npc)
                    effect.remaining -= 1
                    if effect.remaining <= 0:
                        effect.on_end(npc)
                        npc.effects.remove(effect) """
                for effect in npc.effects[:]:
                    effect.remaining -= 1
                    if effect.remaining <= 0:
                        effect.on_end(npc)
                        npc.effects.remove(effect)
                    else:
                        effect.on_tick(npc)

                if npc in gs.debug_npcs.values():
                    display_percepts_table(npc)#I wonder if effects will show up here via self percept

                # --- Ambience Influence + Social Vibe Logging ---
                #This framework sets the stage for scene-level emergent stories, largely un developed
                for loc in game_state.all_locations:
                    if not getattr(loc, "characters_there", None):#does this mean that the location will have 0 ambience if there are no npcs present?
                        continue# nobody present to perceive; raw queries elsewhere still work

                    raw = compute_raw_location_ambience(loc)   # observer-free now
                    for char in loc.characters_there:
                        if not hasattr(char, "mind") or not hasattr(char, "psy"):
                            continue
                        perceived = raw.absorb(char)               # cheap per-character filter

                        char.perceived_ambience = perceived or None
                        """ Replace with a class when a second consumer (the Psy tab, the inspector) actually needs 
                        location/tick and you find yourself duplicating the metadata at three call sites. """

                        for tag, power in perceived.vibes.items():
                            if power > 0.1:
                                char.mind.add_thought(Thought(
                                    subject="Ambience",
                                    content=f"This place feels {tag}",
                                    urgency=round(power * 10),
                                    tags=["ambience", tag],
                                ))
                                char.mind.remove_thought_by_content("No focus")

                        # 2. Log peak vibe
                        peak_tag, peak_power = max(perceived.items(), key=lambda x: x[1], default=("none", 0))

                        # 3. Capture social snapshot
                        #This logic also encapsulated as a func in social_utils
                        social = getattr(char, "social_memory", None)
                        if social is None:
                            print(f"WARNING: {char.name} has no social_memory; skipping snapshot")
                            continue
                        
                        if not social:
                            continue

                        friends_present = []
                        enemies_present = []
                        allies_present = []

                        for other in loc.characters_there:
                            if other is char:
                                continue

                            rel = social.peek_relation(other)   # <-- read-only intent
                            if rel is None:
                                continue

                            if rel.current_type == "friend":
                                friends_present.append(other.name)
                            elif rel.current_type == "enemy":
                                enemies_present.append(other.name)
                            elif rel.current_type == "ally":
                                allies_present.append(other.name)

                        social_data = {
                            "friends_present": friends_present,
                            "enemies_present": enemies_present,
                            "allies_present": allies_present,
                        }


                        # 4. Save semantic ambient snapshot
                        if char.should_log_ambient_scene(loc, peak_tag, peak_power):
                            if char.should_log_ambient_scene(loc, peak_tag, peak_power):
                                update_ambient_scene_memory(
                                    char=char,
                                    loc=loc,
                                    perceived_ambience=perceived,
                                    peak_tag=peak_tag,
                                    peak_power=peak_power,
                                    social_data=social_data,
                                    current_day=game_state.day,
                                    current_hour=game_state.hour,
                                )
                
                # THINK CYCLE
                if hasattr(npc, 'ai') and npc.ai:
                    if role(npc) != "background":
                        from character_components.npc_effects import SleepEffect
                        if npc.has_effect_type(SleepEffect):
                            pass  # sleeping — skip think and action
                        else:
                            think_loops = getattr(npc, "max_thinks_per_tick", 1)
                            for _ in range(think_loops):
                                npc.ai.think(npc.location.region)
                            npc.ai.promote_thoughts()

        #TC2 snapshot displays
        DISPLAY_BY_DEBUG_ROLE = {
            "civilian_liberty": display_civ_liberty,
            "civilian_waitress": display_civ_waitress,
            # civilian_worker omitted — suppresses his display entirely
        }

        for dbg_npc in gs.debug_npcs.values():
            if not dbg_npc:
                continue

            fn = DISPLAY_BY_DEBUG_ROLE.get(dbg_npc.debug_role)
            if fn:
                fn(dbg_npc)

                #At some point, ensure you're calling npc.inventory.clear_recently_acquired() somewhere in the tick loop

        #Choose and Execute Action
        for npc in all_characters:
            if hasattr(npc, 'ai') and npc.ai:
                if role(npc) != "background":
                    if npc.has_effect_type(SleepEffect):
                        pass  # sleeping — skip think and action
                    else:

                        npc.ai.evaluate_thoughts()
                        region = npc.location.region if hasattr(npc.location, 'region') else None
                        action = npc.ai.choose_action(region)

                        if action:
                            result = npc.ai.execute_action(action, region)#result not accessed, but maybe thats ok

                            """ debug_print(
                                npc,
                                f"[ACTIONx] {npc.name} finished {summarize_action(action)}, "
                                f"current_location={npc.location.name}",
                                category="action"
                            ) """

        # STEP 3: Post Stuff 
        for npc in all_characters:

            end_npc_turn(npc)

            if npc is not debug_character:
                continue
            for mem in npc.mind.memory.episodic:
                pass

        #debug_print(npc, f"[DEBUG] debug_character is: {debug_character.name} (id={id(debug_character)})", category="think")
        #debug_character no longer present here
        

        if npc is debug_character:#is debug_character even set? Should we instead use an npc attribute lookup?
            region_knowledges = [
                mem for mem in npc.mind.memory.semantic.get("region_knowledge", [])
                if isinstance(mem, RegionKnowledge) and mem.region_name == npc.region.name
            ]
            print(f"=== REGION KNOWLEDGE: {npc.region.name}, {npc.name} ===")
            if day == 1:
                for i, rk in enumerate(region_knowledges):

                    print(display_region_knowledge_summary(region_knowledges, npc=npc))

        debug_print(npc, "[THOUGHTS — filtered]", "think")
        for thought in npc.mind.thoughts:
            if thought.urgency > 1:
                debug_print(npc, f" - {thought.content} (urgency {thought.urgency})", "think")

    # STEP 4: Sanity Check on Character List
    for c in all_characters:
        if not hasattr(c, "motivation_manager"):
            print(f"[ERROR] Non-character in all_characters: {type(c)} -> {c}")

    for location in all_locations:
        location.recent_arrivals.clear()
        # recent_arrivals lasts exactly one observation cycle/hour/tick

def begin_npc_turn(npc):
    npc.just_arrived = False
    #npc.turn_start_tick = get_game_state().tick
    npc.mind.remove_thought_by_content("No focus")

    # ✅ passive physiological drift
    npc.hunger = min(npc.hunger + 0.5, 20)#edited
    
    #hunger = 20 → starving
    #npc.effort = max(npc.effort - 0.1, 1)
    #original

    npc.effort = max(npc.effort - 1.0, 1)  # 10x normal for testing sleep
    #Revert after confirming the flow works.
    #effort = 1 → exhausted

    #npc.motivation_manager.sync_physiological_motivations()
    tick = get_game_state().hour
    
    #npc.motivation_manager.sync_motivations(tick)
    #pre temp block

    if npc.motivation_manager:
        npc.motivation_manager.sync_motivations(tick)
    else:
        print(
            f"MISSING MOTIVATION MANAGER: "
            f"{npc.name} ({npc.__class__.__name__})"
        )




    npc.time_in_location += 1#might be unused
    npc.mind.decay_thoughts()
    _tick_fun(npc)

def end_npc_turn(npc):
    npc.mind.clear_stale_percepts()
    npc.inventory.clear_recently_acquired()
    npc.just_arrived = False

    #npc.last_action_tick = get_game_state().hour

    # reset observation flag so next tick will allow a fresh observation
    """ if hasattr(npc, "_observed_this_tick"):
        npc._observed_this_tick = False """

    game_state = get_game_state()
    debug_print(f"[TURN] Hour {game_state.hour}, Day {game_state.day}", category="tick")

def _tick_fun(npc):
    loc = npc.location
    gs = get_game_state()
    if getattr(npc, "_last_fun_tick", -1) == gs.hour:
        return
    npc._last_fun_tick = gs.hour#to avoid duplicate fun gains in a single tick/hour
    
    if not loc:
        return
    if "fun" not in getattr(loc, "tags", []):
        return
    if npc.motivation_manager.is_suppressed("have_fun"):
        return

    # Only gain fun if have_fun is the active purpose
    if npc.location_purpose != "have_fun":
        return

    gain = getattr(loc, "fun", 1)
    npc.fun = min(20, npc.fun + gain)

    debug_print(npc, f"[FUN] +{gain} at {loc.name}, fun now={npc.fun}", category="fun")

    if npc.fun >= 10:
        npc.motivation_manager.set_urgency("have_fun", 2)
        npc.motivation_manager.suppress("have_fun", reason="satisfied", duration=4)
        npc.location_purpose_fulfilled = True
        debug_print(npc, f"[FUN] Satisfied at {loc.name}", category="fun")
    
    

