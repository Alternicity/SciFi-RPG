#base.location.py
from base.core_types import LocationBase
from dataclasses import dataclass, field
from typing import Callable, Optional, TYPE_CHECKING, List, Any
import uuid
from perception.perceptibility import PerceptibleMixin
from location.location_security import can_access_sublocation
#from location.location_security import Security
""" MUST NOT import Character.
If you need characters → pass references as "Character" type hints under TYPE_CHECKING """

from character_components.observation_component import can_perceive_sublocation
from  ambience.ambience import Ambience

class LocationItems:
    def __init__(self):
        self.objects_present = []
        self.items_available = []#for sale

@dataclass
class Location(LocationBase):
    name: str = "Unnamed Location"
    id: str = field(default_factory=lambda: str(uuid.uuid4()), init=False)
    region: Optional[Any] = None
    wealth_tier: str = "Normal"
    items: LocationItems = field(default_factory=LocationItems)
    is_shakedown_target: bool = False
    ambience: Ambience = field(default_factory=Ambience)#default_factory
    owner: Optional[Any] = None      # compatibility
    ownership: Optional[Any] = None  # future ECS component
    description: Optional[Any] = None
    parent_location: Optional['Location'] = None

    sublocations: List['Location'] = field(default_factory=list)
    perceptible_from_parent: bool = False


    controlling_faction: Optional[Any] = None
    tags: list[str] = field(default_factory=list)
    menu_options: List[str] = field(default_factory=list)
    security = None#?

    
    robbable: bool = False
    is_open: bool = True
    condition: str = "Clean"
    fun: int = 0
    is_concrete: bool = False
    secret_entrance: bool = False
    entrance: List[str] = field(default_factory=list)  # Default to an empty list
    upkeep: int = 0
    CATEGORIES = ["residential", "workplace", "public"]
    is_workplace: bool = False
    characters_there: list = field(default_factory=list)  # Tracks characters present at this location
    recent_arrivals: list = field(default_factory=list)
    is_public_facing: bool = False
    employees_there: list = field(default_factory=list)
    # Instance-specific categories field
    categories: List[str] = field(default_factory=list) #ALERT

    power_component: Optional[Any] = None
    """ requires_power: bool = False
    power_supplier: Optional['Location'] """

    def __post_init__(self):
        
        super().__init__(self.name, tags=getattr(self, "tags", None))
        # initialise structured items container
        #self.items = LocationItems()

        #print(">>> Location.__post_init__ CALLED for", self)

        """ With dataclasses, the canonical pattern is:
        define the field with init=False
        initialise it in __post_init__
        This is exactly what __post_init__ is for """

    def get_percept_data(self, observer=None):
        accessible = True
        visible = True
        
        data = {
            "name": self.name,
            "description": self.name,
            "type": self.__class__.__name__,
            "origin": self,
            "accessible": accessible,
            "visible": visible,
            "tags": list(getattr(self, "tags", [])),
        }
        if hasattr(self, "_postprocess_percept"):
            data = self._postprocess_percept(data, observer)
            data["_postprocessed"] = True
        return data



    @property
    def social_tables(self):

        return [
            o for o in self.items.objects_present
            if "social" in getattr(o, "tags", [])
        ]

    @property
    def objects_present(self):
        return self.items.objects_present
    
    @objects_present.setter
    def objects_present(self, value):
        self.items.objects_present = value

    def get_sublocation(self, name):
        """
        Return the first sublocation with the given name,
        or None if it doesn't exist.
        """

        return next(
            (
                sublocation
                for sublocation in self.sublocations
                if sublocation.name == name
            ),
            None,
        )

    def has_security(self):
        return self.security and (
            self.security.level > 1 or
            self.security.surveillance or
            self.security.alarm_system or
            len(self.security.guards) > 0
        )

    @property
    def security_level(self):
        return self.security.level if self.security else 0

    def get_menu_options(self, character):
        """Returns only the static menu options defined in a location.
        For player centric program flow"""
        return self.menu_options  # No need to involve dynamic_options here

    
    def get_front_of_house_staff(self):
        staff = []
        for c in self.characters_there:
            emp = getattr(c, "employment", None)#is this testing the self /locations attribute? OR just whether characters_there have this?
            if not emp:
                continue
            if emp.workplace is self and emp.role_type == "front_of_house":#using emp.role_type to match to a string
                staff.append(c)
        return staff


    def update_dynamic_ambience(self):
        employees = self.employees_there if isinstance(self, WorkplaceMixin) else []#was originally designed to use Cafe as a test case
        total_fun = sum(c.fun for c in self.characters_there + employees)#add the locations fun

        self.ambience.vibes["fun"] = min(total_fun / 100, 1.0)  # normalize to 0-1 (Not set in stone)
        if len(self.characters_there) > 3:
            self.ambience.vibes["social"] = 0.4 + len(self.characters_there) * 0.05

        #Do the following functions need to change to suit a dataclass?
    def list_characters(self, exclude=None):
        if exclude is None:
            exclude = []

        present = []
        if hasattr(self, "characters_there"):
            present += self.characters_there
        """ if isinstance(self, WorkplaceMixin):
            present += self.employees_there """

        # Remove excluded
        present = [c for c in present if c not in exclude]
        return present


    @property
    def requires_power(self):
        return (
            self.power_component.requires_power
            if self.power_component
            else False
        )

    @property
    def power_supplier(self):
        return (
            self.power_component.power_supplier
            if self.power_component
            else None
        )

    @property
    def is_powered(self):
        if not self.power_component:
            return False
        return self.power_component.has_power

    def has_category(self, category):
        return category in self.categories
    
    def add_entrance(self, *entrance):
        self.entrance.extend(entrance)
        print(f"entrance added to {self.name}: {', '.join(entrance)}")

    def has_item(self, item_name: str) -> bool:
        return any(obj.name.lower() == item_name.lower() for obj in self.objects_present)

    def to_dict(self):
        return {"name": self.name, "region": self.region.name if self.region else "None"}


    def __repr__(self):
        return f"{self.name}"  # Just return the name directly


class CommercialLocation:
    """Marker mixin: location conducts transactions"""
    register_initial_cash = 300

class Sublocation(Location, PerceptibleMixin):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.accessible_roles = []
        """ This is a hand-written __init__ on a class whose parents are dataclasses. 
        LunaSanctum is a @dataclass and inherits from this non-dataclass __init__. 
        That works today (your run is clean), but it's fragile — a hand-rolled __init__ that calls
        super().__init__(*args, **kwargs) will get whatever the dataclass machinery generates for Location,
        and if anyone adds a required field to Location it can silently mis-order. 
        The standard pattern is to let @dataclass generate __init__ and use __post_init__ for side effects: """

        """ @dataclass
        class Sublocation(Location, PerceptibleMixin):
            accessible_roles: list = field(default_factory=list)

            def __post_init__(self):
                super().__post_init__() """   # if Location has one
    
    def get_percept_data(self, observer=None):
        accessible = True
        visible = True
        if observer:
            accessible = can_access_sublocation(observer, self)
            visible = can_perceive_sublocation(observer, self)

        data = {
            "name": self.name,
            "description": self.name,
            "type": "Sublocation",
            "origin": self,
            "accessible": accessible,
            "visible": visible,
            "parent": getattr(self.parent_location, "name", None),
            "tags": list(getattr(self, "tags", [])),
        }
        if hasattr(self, "_postprocess_percept"):
            data = self._postprocess_percept(data, observer)
            data["_postprocessed"] = True
        return data