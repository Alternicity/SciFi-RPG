# base.character.py
from base.core_types import CharacterBase
from base.posture import Posture

from perception.perceptibility import PerceptibleMixin
from typing import Callable, Any
from debug_utils import debug_print

class Character(PerceptibleMixin, CharacterBase):
    
    VALID_SEXES = ("male", "female")  # Class-level constant
    VALID_RACES = ("Terran", "Martian", "Italian", "Portuguese", "Irish", "French", "Chinese", "German", "BlackAmerican", "Indian", "IndoAryan", "IranianPersian", "Japanese", "WhiteAryanNordic")
    
    _next_id = 1

    is_concrete = False
    def __init__(
        self,
        name,
        race,
        sex,
        region,
        location,
        sublocation=None,
        age=25,
        is_player=False,
        ai=None,

        #motivations=None,
        #very old, maybe not used

        preferred_actions=None,
        behaviors=None, #unused, possibly deprecate in favour of preferred_actions, as it overlaps
        partner=None,
        fun=1,# integer attributes have a 1-20 scale
        hunger=1,
        faction=None,
        strength=10,
        agility=10,
        intelligence=10,
        concentration = 10,
        luck=10,
        psy=10,
        charisma=10,
        toughness=10,
        observation=10,
        morale=10,
        status=None,
        loyalties=None,
        custom_skills=None,
        **kwargs,
        
    ):

        super().__init__()

        self.id = Character._next_id#put this after the super() call?
        Character._next_id += 1

        self.alive = True
        self.region = region
        self.location = location
        self.sublocation = None

        self.age = age
        self.parents: list["Character"] = []
        self.children: list["Character"] = []


        self.placement_locked = False #TC npc variable
        self.current_destination = location
        self.previous_location = None#we also have this
        self.recently_visited = []  # list of (location, tick) tuples, max last 3
        self.home_region = None
        self.just_arrived = False
        self.just_left_location = False
        self.time_in_location = 0
        self.location_purpose = None  # set when arriving: "eat", "work", "have_fun"
        self.location_purpose_fulfilled = False
        self.last_greeted_at = None

        self.current_social_group = None
        self.current_interaction_target = None#not used in cafe/service interaction (yet)
        self.current_conversation = None

        self.name = name
        self.first_name = None
        self.family_name = None
        self.family = None # Will hold a Family component added after instantiation
        self.debug_role = None
        self.is_scenario_npc = False
        self.is_player = False
        self.is_test_npc = False  # Deprecated
        self.effort = 10 #1-20 scale, 1 is very tired, 20 is high energy both mental and physical
        self.personality = None
        self.effects = []  # list of effect objects

        self.is_peaceful_npc = False
        self.has_plot_armour = False
        self.ai = ai  # added at instantiation as a component
        self.residences = []

        self.current_bed = None

        self.is_homeless = False
        self.base_preferred_actions = {}

        #self._initial_motivations = motivations
        #probably deprecatred

        self.motivation_manager = None
        self.skills = self.default_skills()
        # Individual character preferences (overrides base)
        self.preferred_actions = preferred_actions if preferred_actions else {}
        self.is_alert = False
        
        self.posture = Posture.STANDING
        self.seated_at = None
        self.current_furniture = None

        self.intelligence = intelligence
        self.mind = None
        self.max_thinks_per_tick = kwargs.get("max_thinks_per_tick", 1)#should be hour
        self._last_promote_hour = -1 #promoting thoughts to anchor should happen only once
        self.curiosity = None#See big five code
        self.concentration = concentration
        self.task_manager = None#undeveloped system, utilityAI does not use this. Tasks will be recipes issued by high status
        #npcs to their subordinates, please ignore for now.
        self.self_awareness = None
        self.race = race
        self.sex = sex
        self.clothing = None
        self.notable_features = []#"tattoos", "scarred face" etc
        self.bloodstained = None  # Will hold a reference to a Character or a string of name/ID. ie whose blood?
        self.is_visibly_wounded = False
        self.overall_impression = None
        self.aura = None
        self.appearance = {
        "race": self.race,
        "sex": self.sex,
        "clothing": self.clothing,
        "notable_features": self.notable_features,
        "bloodstained": self.bloodstained,  # This can be None, a Character, or a string
        "is_visibly_wounded": self.is_visibly_wounded,
        "overall_impression": self.overall_impression  # To be updated by observers
    }
        self.current_anchor = None

        self.self_esteem = 10  # Neutral starting value. Goes up with needs met, down with increasing hunger or
        #status loss, or lack of money, or failure, or bad personal events. Currently unused.
        self.observation = kwargs.get("observation", 10)  # Determines perception ability

        self.isArmed = False
        self.hasRangedWeapon = False
        self.hasMeleeWeapon = False
        self.employment = None#object added as a component at instantiation, or during sim flow

        self.partner = partner
        self.partner_presumed_location = None
        #self.perceived_ambience = None
        self.social_memory = None

        """ SocialMemory is a single object, not a list. self.semantic = {cat: [] for cat in MEMORY_CATEGORIES} 
        initializes every category to a list, but SocialMemory is a class with owner, relations. 
        So semantic["social"] probably holds a single SocialMemory, not a list. If so, query_memory_by_tags iterating
        over it will misbehave. Worth checking. RegionKnowledge.add_region_knowledge appends to a list, but 
        SocialMemory.get_relation mutates a dict. Two different access patterns in the same dict. """

        self.faction = faction
        self.fun = kwargs.get("fun", fun)
        self.fun_prefs = None
        self.hunger = kwargs.get("hunger", hunger)
        self.strength = strength
        self.agility = agility
        self.luck = luck
        self.psy = psy
        self.charisma = charisma
        self.toughness = toughness
        self.morale = morale
        self.status = status
        self.primary_status_domain = kwargs.get("primary_status_domain", "public")
        self.health = 100 + toughness
        self.wallet = None
        self.inventory_component = None
        self.access_component = None#add an ecs component after instantiation
        #I predict this will break all npc.inventory type calls
        # Initialize loyalties as a dictionary
        self.loyalties = kwargs.get("loyalties", {})  # Default to empty dictionary if not provided

    # Assign faction HQ if applicable
        if self.faction and hasattr(self.faction, "HQ"):
            self.current_location = self.faction.HQ  # Ensure faction members start in HQ
        
        self.observation_component = None


    def get_ambient_effect(self):
        """Personality-driven ambience emission. Each trait is a field source."""
        eff = {}
        def add(k, v):
            if v > 0: eff[k] = eff.get(k, 0.0) + v

        p = self.personality
        add("social",     max(0.0, (p.extroversion    - 10) / 20))   # 11-20 → 0.05-0.5
        add("mystery",    max(0.0, (p.curiosity       - 10) / 20))
        add("order",      max(0.0, (p.discipline      - 10) / 20))
        add("peace",      max(0.0, (p.agreeableness   - 10) / 20))
        add("danger",     max(0.0, (p.neuroticism     - 10) / 20))

        # Effects modulate (Wounded → danger, Inebriated → chaos/social, Caffeine → clarity)
        for e in self.effects:
            for k, v in (e.get_ambient_effect() if hasattr(e, "get_ambient_effect") else {}).items():
                add(k, v)
        return eff

    def get_observable_traits(npc):

        traits = []

        traits.extend(
            npc.appearance["notable_features"]
        )

        for effect in npc.effects:
            traits.extend(
                effect.visible_symptoms()
            )

        return traits

    def role_at(self, location):
        if self.employment and self.employment.workplace is location:
            return "employee"
        return "visitor"

    def observe(self, *args, **kwargs):
        """Delegates the actual observation logic to the ObservationComponent."""

        #print(f"{self.name} observing... from class Character def observe")

        if not hasattr(self, "observation_component") or self.observation_component is None:
            raise RuntimeError(
                f"{self.__class__.__name__} has no ObservationComponent but observe() was called."
            )

        return self.observation_component.observe(*args, **kwargs)#4th call

    @property
    def home(self):#primary residence
        return self.residences[0] if self.residences else None

        # compatibility shim — DO NOT REMOVE until migration is complete
    @property
    def percepts(self):
        """Compatibility shim.
        Eventually all perception will live inside observation_component.
        For now, if the observation component exists, delegate to it.
        Otherwise fall back to the old _percepts dict.
        """
        if self.observation_component is not None:
            return self.observation_component.percepts
        return self._percepts

    @property
    def inventory(self):
        if self.inventory_component:
            return self.inventory_component.inventory
        return None
    #compatibility property. Needed bc I removed self.inventory

    def get_ambience_filter(self, vibe: str) -> float:#Later possibly rename to get_psy_filter
        psy = self.psy
        if psy >= 18:      base = 1.5
        elif psy >= 16:    base = 1.25
        elif psy >= 14:    base = 1.0
        elif psy >= 12:    base = 0.8
        elif psy >= 10:    base = 0.65
        elif psy >= 8:     base = 0.55
        else:              base = 0.5
        preferences = getattr(self, "ambience_preferences", {})
        return base * preferences.get(vibe, 1.0)

    def should_log_ambient_scene(self, loc, peak_tag, peak_power):
        char=self
        last = char.mind.memory.semantic.get("ambient_vibes", [])
        if not last:
            return True

        prev = last[-1]
        return (
            prev["location"] != loc.name or
            prev["top_vibe"] != peak_tag or
            abs(prev["power"] - peak_power) > 0.2
        )

    def register_anchor(self, anchor):
        """
        Registers an Anchor with this character.
        """
        if not hasattr(self, "anchors"):
            self.anchors = []

        # filter out None anchors
        if anchor is None:
            return

    @property
    def is_on_shift(self):
        return bool(self.employment and self.employment.is_on_shift)

    @property
    def just_got_off_shift(self):
        return bool(self.employment and self.employment.just_got_off_shift)

    def get_preferred_actions(self):
        """Return combined preferences (base + individual)."""
        combined = self.base_preferred_actions.copy()
        combined.update(self.preferred_actions)  # Individual prefs override base
        return combined
    
    def get_attribute(self, name):
        return getattr(self, name, 0)  # default to 0 if not found
    
    def add_preferred_action(self, action: Callable, target: Any):
        """Add a preferred action for this character."""
        self.preferred_actions[action] = target

    def remove_preferred_action(self, action: Callable):
        """Remove a preferred action."""
        self.preferred_actions.pop(action, None)

    def display_location(self, verbose=False):
        region_name = self.region.name if hasattr(self.region, "name") else str(self.region)
        location_name = self.location.name if hasattr(self.location, "name") else str(self.location)
        sublocation = getattr(self, "sublocation", None)

        if not self.region or not self.location:
            if verbose:
                print(f"Decisions.. {self.name} is in {self.region} but no specific location")
            return f"{region_name}, {location_name}"

        if sublocation:#sublocations is an underdeveloped feature. Basic world structure is regions have locations.
            return f"{region_name}, {location_name}, {sublocation}"
        return f"{region_name}, {location_name}"
    
    def get_appearance_description(self):
        parts = []
        if self.appearance.get("bloodstained"):
            parts.append("bloodstained")
        if self.appearance.get("is_visibly_wounded"):
            parts.append("wounded")
        

        parts.append(self.race)
        parts.append(self.sex)

        clothing = self.appearance.get("clothing", "indistinct clothing")
        if clothing:
            parts.append(f"wearing {clothing}")

        features = self.appearance.get("notable_features", [])
        if features:
            parts.extend(features)

        faction_clues = self.appearance.get("faction_semiotics", [])
        if faction_clues:
            parts.append(f"faction symbols: {', '.join(faction_clues)}")

        return " ".join(filter(None, parts))
    
    def default_skills(self):
        # Basic human-level skills, will likely expand and need to become an npc component
        return {
            "stealth": 4,
            "melee_attack": 2,
            "melee_defend": 3,
            "dodge": 2,
            "persuasion": 5,
            "threaten": 3,
            "complain": 7,
        }
    
    def alert(self, instigator):
        print(f"{self.name} has been alerted by {instigator.name}!")
        self.is_alert = True
        
    def get_skill(self, skill_name):
        return self.skills.get(skill_name, 1)  # Minimum 1

    def perceive_current_location(self):
        """
        Compatibility wrapper: the canonical perception entrypoint is observe().
        Keep this small so code that calls perceive_current_location() still works.
        """

        # Delegate entirely to observe(). Do not compute or mutate percept lists here.
        # Pass location and prefer the location's perceptible list if available.
        self.observe(location=self.location, region=self.region)

    def get_percept_data(self, observer=None): #stays here
            #Return perceptual information for this character. Self perception.
            tags = ["human"]

            observable_traits = self.get_observable_traits()

            hunger = self.motivation_manager.get_motivation("eat")
            if hunger and hunger.urgency >= 5:
                tags.append("hungry")
            if self.bloodstained:#this stuff below could maybe be sent throught percepts
                tags.append("bloodstained")
            if self.is_visibly_wounded:
                tags.append("wounded")
            if getattr(self, "seated_at", None):
                tags.append("seated")
            

            urgency = hunger.urgency if hunger else 1

            data = {
                "name": self.name,
                "type": self.__class__.__name__,
                "sex": self.sex,
                "race": self.race,
                "description": f"{self.name}, a {self.__class__.__name__}",
                "region": self.region.name if getattr(self, "region", None) else "Unknown",
                "location": self.location.name if getattr(self, "location", None) else "Unknown",
                "sublocation": self.sublocation.name if getattr(self, "sublocation", None) else "Unknown",

                "observable_traits": observable_traits,
                "posture": self.posture,
                "seated_at": self.seated_at,


                "origin": self,
                "tags": tags,
                "urgency": urgency,
                "source": None,
                "menu_options": [],
                "has_security": getattr(self, "has_security", lambda: False)()
            }
            if hasattr(self, "_postprocess_percept"):
                data = self._postprocess_percept(data, observer)
                data["_postprocessed"] = True

            return data

    def _postprocess_percept(self, data, observer):#new
        return data
    
    def perceive_event(self, percept: dict):
        """
        Called when some external event (like a robbery) forces a perception.
        """
        key = percept["description"] if "description" in percept else f"event_{id(percept)}"
        self.update_percepts([percept])

    def perceive_object(self, obj):
        """
        Perceive an object in the world. Can be overridden by subclasses.
        """
        if isinstance(obj, PerceptibleMixin):
            percept = obj.get_percept_data(observer=self)
            if percept:
                self.update_percepts([percept])

                if 'description' not in percept:
                    print(f"ERROR: Object {obj} (type: {type(obj)}) has no 'description' key in its percept: {percept}")

    @percepts.setter
    def percepts(self, new_percepts):
        """Compatibility setter.
        If the observation component exists, delegate to it.
        Otherwise fall back to legacy _percepts storage.
        """

        # Validate — percepts must remain dict-like during migration
        if not isinstance(new_percepts, dict):
            raise ValueError("Percepts must be a dict during migration.")

        # If the new observation component is active, store them there
        if self.observation_component is not None:
            # Ensure the component exposes a setter too
            self.observation_component.percepts = new_percepts
            return

        # Otherwise use the legacy storage
        self._percepts = new_percepts

    def update_percepts(self, new_percepts):
        self.observation_component.update_percepts(new_percepts)

    def add_percept_from(self, obj):
        self.observation_component.add_percept_from(obj)

    def get_percepts(self, sort_by_salience=True):
        return self.observation_component.get_percepts(sort_by_salience=sort_by_salience)

    @property
    def whereabouts(self):
        """Returns the character's full whereabouts dynamically."""
        region_name = self.region.name if hasattr(self.region, "name") else self.region
        location_name = self.location.name if hasattr(self.location, "name") else self.location
        sublocation = getattr(self, "_sublocation", None)
        print(f"DEBUG: Accessing whereabouts -> region: {region_name}, location: {location_name}")
        #Elsewhere in the code, print is being deprecated in favor of custom debug_print which has filtering
        return f"{region_name}, {location_name}" + (f", {sublocation}" if sublocation else "")

    def adjust_self_esteem(self, amount):
        self.self_esteem = max(0, min(100, self.self_esteem + amount))

    def prefers_action(self, action):
        """Check if an action aligns with the character's behaviors."""
        action_behavior_map = {
            "Eat": "Eating",
            "Steal": "Thievy",
            "Talk": "Social",
        }
        return action_behavior_map.get(action) in self.behaviors

    def __repr__(self):
        return f"<Character: {self.name}, Location: {getattr(self, 'location', 'Unknown')}>"
    
    def get_loyalty(self, group):
        """
        Get the loyalty level to a specific group. Returns 0 if the group is not in the dictionary.
        """
        return self.loyalties.get(group, 0)

    def update_loyalty(self, group, amount):
        """
        Update the loyalty to a specific group. If the group is not in the dictionary, add it.
        """
        self.loyalties[group] = self.loyalties.get(group, 0) + amount
        #if loyalty goes <0 a treachery event might be triggered

    def set_partner(self, partner):
        #unused. partners are set during world creation for now
        if partner is None or isinstance(partner, Character):
            self.partner = partner
        else:
            raise ValueError("Partner must be a Character object or None.")

    def remove_partner(self):
        """Removes the partner (sets it to None)."""
        self.partner = None

    def update_location(self, region, location):
        """Update the character's current location."""
        self.current_location.region = region
        self.current_location.location = location

    def get_current_region(self):
        """Get the current region."""
        return self.location.region

    def get_current_location(self):
        """Get the current location within the region."""
        return self.location.location

    def has_effect(self, effect_name):
        return any(e.name == effect_name for e in self.effects)

    def has_effect_type(self, effect_type):
        return any(isinstance(e, effect_type) for e in self.effects)

    def get_effect(self, effect_type):
        for e in self.effects:
            if isinstance(e, effect_type):
                return e
        return None

    def apply_effect(self, effect):
        debug_print(self, f"Applying effect: {effect.name}", category="effect")
        effect.on_start(self)
        self.effects.append(effect)

        