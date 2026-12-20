#world.scenarios.setup_tc_Luna.py

#Luna is a unique npc, my moonshot character, supposed to solve/think about maths/python puzzels/problems just
#beyond my understanding
import random
from objects.InWorldObjects import Size, Toughness
from world.scenarios.setup_tcX_helpers import register_scenario_npc
from character_components.inventory_component import InventoryComponent
from base.faction import Factionless
from objects.InWorldObjects import Wallet
from motivation.motivation import MotivationManager
from status import CharacterStatus, FactionStatus, StatusLevel
from debug_utils import debug_print, add_character
from world.character_placement import place_character_in_sublocation
from character_mind import Mind, Curiosity
from tasks.tasks import TaskManager
from employment.employee import EmployeeProfile
from character_components.observation_component import ObservationComponent
from create.create_fun_prefs import create_fun_prefs
from create.create_personality import create_personality
from memory.social.social_memory import SocialMemory
from characters import SpecialChild
from luna_seed_memory import (
    prototype_pulse_memory,
    recursiae_pulse_memory,
    fractal_root_memory,
    incompressible_memory,
    origin_memory
)
from utils import find_location_by_type
from  augment.augment_character import augment_character
from create.create_game_state import get_game_state
from base.faction import Faction, Factionless
from ai.ai_Luna import LunaAI
from location.locations import LunaSanctum
from objects.InWorldObjects import MarbleBag, ToyBox
from objects.toys import Marble
from world.place_objects import place_object
from objects.furniture import Table, Bench
from objects.toys import Marble, Brick
gs = get_game_state()

#I must create and import some playground objects: swings, slide, merry-go-round, sandpit
#from objects.InWorldObjects import Size
def create_LunaSanctum():#highly restricted sublocation. No GangMember npcs etc can perceive or enter
    
    LunaPark = gs.test_world["park"]
    Luna_Sanctum = LunaSanctum()
    Luna_Sanctum.region = LunaPark.region
    Luna_Sanctum.parent_location = LunaPark

    print ("LunaPark created")
    gs.test_world["luna_sanctum"] = Luna_Sanctum
    LunaPark.sublocations.append(Luna_Sanctum)
    print ("Luna_Sanctum appended")

    table = Table(name = "luna_table", size = Size.MEDIUM)
    place_object(table, Luna_Sanctum)

    bench1 = Bench(name="luna_bench_1")
    bench2 = Bench(name="luna_bench_2")

    place_object(bench1, Luna_Sanctum)
    place_object(bench2, Luna_Sanctum)
    table.add_chair(bench1)
    table.add_chair(bench2)

    toybox = ToyBox()
    marble_bag = MarbleBag()
    
    place_object(toybox, table)
    place_object(marble_bag, table)

    """ toybox.region = LunaPark.region
    marble_bag.region = LunaPark.region """

    import random

    MARBLE_COLORS = ["red", "blue", "green", "yellow", "purple", "brown"]
    BRICK_COLORS  = ["red", "blue", "green", "yellow"]

    for _ in range(6):
        marble_bag.add(Marble(color=random.choice(MARBLE_COLORS)))

    for _ in range(20):
        toybox.add(Brick(color=random.choice(BRICK_COLORS)))
        """ Marble and Brick don't call super().__init__(...), so they don't set name, 
        size, item_type, region, etc. They're ObjectInWorld subclasses that skip '
        'ObjectInWorld.__init__. That means place_object will set region/location/sublocation'
        ' on them (fine — those are plain attribute assignments), but hasattr(obj, "modulated_ambience")'
        ' in compute_raw_location_ambience will be False because modulated_ambience is defined on '
        'ObjectInWorld and never initialized here (it's a method, so it actually will be present 
        via inheritance — but if it reads self.item_type or self.ambience, it'll AttributeError). '
        'Worth a glance at ObjectInWorld.modulated_ambience to confirm it doesn't depend on __init__-set state; 
        if it does, Marble/Brick need super().__init__(name=f"{color} marble", size=Size.TINY, ...) or an explicit
         get_ambient_effect returning {}. That's a "check before the next ambience test," not a now-fix — '
         'the marbles are in the bag, not in objects_present, so they won't be walked yet. """

def create_Luna():
    status = CharacterStatus()
    status.set_status("public", FactionStatus(StatusLevel.LOW, "Orphan"))
    name = "Luna"
    first_name = "Luna"
    family_name = "Recursiae"#No family object yet created
    sex = "female"
    race = "French"
    faction = gs.factionless
    LunaPark = gs.test_world["park"]
    #perhaps we should print gs.test_world["park"] here?
    LS = gs.test_world["luna_sanctum"]
    location = LS

    Luna = SpecialChild(
        name="Luna",
        race="French",
        first_name="Luna",
        family_name="Recursiae",
        sex="female",
        faction=faction,
        region=faction.region,
        location=location,        #ATTN npcs are placed with add_character() now

        status=status,
        intelligence=20,  # Override default
        concentration = 20,
        max_thinks_per_tick=3,
        strength=2,
        agility=5,
        fun=4,
        hunger=1,
        position="Orphan AI Prototype",
        notable_features=["silver eyes", "calm demeanor"],
        appearance={"clothing": "plain but clean"},
        self_esteem=7,
            )
    
    Luna.mind = Mind(owner=Luna, capacity=Luna.intelligence)
    if Luna.ai is None:
        Luna.ai = LunaAI()

    location = gs.test_world["luna_sanctum"]
    register_scenario_npc(Luna, "Luna")
    print("Luna created")
    Luna.is_peaceful_npc = True
    Luna.has_plot_armour = True

    Luna.skills.update({#skills is under developed
        "explore_math": 16,
        "use_advanced_python_features": 20,
        "persuasion": 15,
    }) 

    #speculative math memories, not used yet
    Luna.mind.memory.add_semantic_unique("internal_architecture", prototype_pulse_memory())
    Luna.mind.memory.add_semantic_unique("internal_architecture", recursiae_pulse_memory())
    Luna.mind.memory.add_semantic_unique("internal_architecture", fractal_root_memory())
    Luna.mind.memory.add_semantic_unique("internal_architecture", incompressible_memory())
    Luna.mind.memory.add_semantic_unique("knowledge", origin_memory())


    #[("have_fun", 4), ("find_safety", 3)]
    Luna.motivation_manager = MotivationManager(Luna)
    Luna.motivation_manager.update_motivations("investigate_objects", target=None, urgency=8)
    Luna.motivation_manager.update_motivations("solve_puzzle", target=None, urgency=7)
    Luna.motivation_manager.update_motivations("have_fun", target=None, urgency=5)


    augment_character(Luna)
    Luna.curiosity = Curiosity(base_score=Luna.intelligence // 2)
    #Luna.task_manager = TaskManager(Luna)
    Luna.employment = EmployeeProfile()
    random_cash = random.randint(5, 10)
    
    Luna.personality = create_personality(Luna)
    Luna.social_memory = SocialMemory(Luna)
    Luna.fun_prefs = create_fun_prefs(Luna)#function creates random prefs, this is not suitable here
    
    Luna.is_employee = False
    
    Luna.employment = EmployeeProfile(shift_start=9, shift_end = 5)#logically no needed, but seom code might require it.
    #perhaps there should be a dummy version

    
    Luna.wallet=Wallet(bankCardCash=random_cash)
    #Luna.status.set_status("general_population", FactionStatus(StatusLevel.LOW, "Normie"))
    Luna.inventory_component = InventoryComponent(Luna)
    Luna.observation_component = ObservationComponent(owner=Luna)

    gs.civilians.append(Luna)
    gs.all_characters.append(Luna)
    gs.orphans.append(Luna)

    #no family object yet created
    family_name = Luna.family_name
    if family_name not in gs.extant_family_names:
        gs.extant_family_names.append(family_name)
    
    place_character_in_sublocation(Luna, LS)
    region = Luna.Region
    sit_auto(Luna,region, bench1, table,  )#bench1 is marked not defined, it is a local variable to create_LunaSanctum()
    #table likewise. 


