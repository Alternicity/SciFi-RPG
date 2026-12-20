#objects.trees_and_plants.py
from dataclasses import dataclass, field
from typing import List, Dict

from objects.InWorldObjects import ObjectInWorld, Toughness, Size, ItemType

VALID_FOLIAGE_COLORS = [
    "green", "gold", "red", "orange", "purple", 
    "silver", "iridescent", "transparent"
]

@dataclass
class Tree(ObjectInWorld):
    name: str
    is_imaginary: bool = False
    is_deciduous: bool = True
    foliage_color: str = "green"
    geometry: str = "natural"
    resonance_factor: float = 1.0  # amplifies ambient effects
    golden_ratio_influence: float = 0.0
    tags: List[str] = field(default_factory=lambda: ["plant", "natural"])

    def __post_init__(self):
        ObjectInWorld.__init__(
            self,
            name=self.name,
            item_type=ItemType.PLANT,
            size=Size.LARGE,
            toughness=Toughness.NORMAL,
            price=0,
            blackmarket_value=0,
        )
        #no base_ambience assignment — get_ambient_effect is the source

    def get_ambient_effect(self):
        return {
            "peace": self.resonance_factor,
            "clarity": self.golden_ratio_influence
        }
        #canonical pattern: get_ambient_effect() is the override point, base_ambience
        #  is a static fallback for classes that don't override.

@dataclass
class Plant(ObjectInWorld):
    name: str
    is_imaginary: bool = False
    is_deciduous: bool = True
    foliage_color: str = "green"
    geometry: str = "natural"
    placement_quality: str = "neutral"
    resonance_factor: float = 1.0
    golden_ratio_influence: float = 0.0
    #no tags here pls, bc its a dataclass inheriting from a non dataclass


    def __post_init__(self):
        ObjectInWorld.__init__(
            self,
            name=self.name,
            item_type=ItemType.PLANT,
            size=Size.SMALL,
            toughness=Toughness.FRAGILE,
            price=5,
            blackmarket_value=1,
        )#don't assign base_ambience in __post_init__, let get_ambient_effect be the source


    def get_ambient_effect(self):
        total = {}
        if self.resonance_factor > 0:
            total["peace"] = self.resonance_factor
        if self.golden_ratio_influence > 0:
            total["clarity"] = self.golden_ratio_influence
        return total
    
    @property
    def tags(self):
        return ["plant"]

@dataclass
class GoldenRatioTree(Plant):
    name: str = "Golden Spiral Tree"
    geometry: str = "phi_spiral"
    resonance_factor: float = 1.5
    golden_ratio_influence: float = 2.0
    foliage_color: str = "gold"
    #ObjectInWorld has get_ambient_effect() now.
    #classes needing overrides are the ones that compute differently (GoldenRatioTree, SingleRose, OakTree if using resonance_factor).

#"What I receive, I reshape. What I shape, I become"
#That is pretty good. Maybe my imaginary trees need recursion built into their resonance.


@dataclass
class BonsaiTree(Plant):
    name: str = "Bonsai"
    geometry: str = "miniature"
    resonance_factor: float = 0.9#maybe deprecated, early ambience type code
    golden_ratio_influence: float = 0.4
    #we can give it some decriptive attributes here for the display function
    @property
    def tags(self):
        return super().tags + ["zen", "focus"]
#Let some plants carry deeper symbolic meaning:
#symbolism: List[str] = field(default_factory=list)

@dataclass
class Rose(Plant):
    name: str = "Rose"
    colour: str = "red"   # ← the variant axis
    symbolism: List[str] = field(default_factory=list)

    ROSE_SYMBOLISM = {
        "red":    ["love", "passion", "desire"],
        "white":  ["purity", "remembrance", "innocence"],
        "yellow": ["friendship", "joy", "jealousy"],
    }
    ROSE_AMBIENCE = {
        "red":    {"peace": 0.8, "clarity": 0.3, "passion": 0.4},
        "white":  {"peace": 1.0, "clarity": 0.5, "memory": 0.3},
        "yellow": {"peace": 0.6, "clarity": 0.4, "social": 0.3},
    }

    def __post_init__(self):
        super().__post_init__()  # or ObjectInWorld.__init__(self, ...) — see note
        self.symbolism = self.ROSE_SYMBOLISM.get(self.colour, [])
        self.resonance_factor = self.ROSE_AMBIENCE.get(self.colour, {}).get("peace", 1.0)
        self.golden_ratio_influence = self.ROSE_AMBIENCE.get(self.colour, {}).get("clarity", 0.0)

    """ The one thing to watch: ROSE_AMBIENCE and Plant's resonance_factor/golden_ratio_influence are'
    now two representations of the same number. If someone sets rose.resonance_factor = 5 at runtime,
    ROSE_AMBIENCE doesn't know. """

    def get_ambient_effect(self):
        return dict(self.ROSE_AMBIENCE.get(self.colour, {}))
    
""" @dataclass
class SingleRose(Plant):
    name: str = "Single Rose"
    symbolism: List[str] = field(default_factory=lambda: ["love", "grace", "remembrance"])
    resonance_factor: float = 1.2
    golden_ratio_influence: float = 0.5
    foliage_color: str = "red" """




class Xanphil(ObjectInWorld):
    is_concrete = True

    def __init__(self):
        super().__init__(
            name="Xanphil",
            toughness=Toughness.FRAGILE,
            item_type="plant",
            size=Size.SMALL,
            blackmarket_value=100,
            price=0,
            legality=True
        )
        self.foliage_color = "silver"
        self.resonance_factor = 1.1
        self.golden_ratio_influence = 0.5
        self.imaginary = True
        self.symbolism = ["psy", "transcend"]
        self.base_ambience = {
            "psy": 0.5,
            "transcendence": 0.5
        }

    def get_percept_data(self, observer=None):
        base = super().get_percept_data(observer)
        base.update({
            "tags": ["plant", "imaginary", "psy", "transcendent"],
            "symbolism": self.symbolism
        })
        return base

# Normal Trees
#AttributeError: 'OakTree' object has no attribute 'base_ambience' Expensive_furniture does
@dataclass
class OakTree(Tree):
    name: str = "Oak Tree"
    foliage_color: str = "green"
    resonance_factor: float = 1.1
    is_deciduous: bool = True

@dataclass  
class DustPalm(Tree):
    """Colony-world tree — adapted to arid conditions."""
    name: str = "Dust Palm"
    foliage_color: str = "silver"
    resonance_factor: float = 0.9
    is_deciduous: bool = False
    is_imaginary: bool = False
    tags: List[str] = field(default_factory=lambda: ["plant", "natural", "colony"])

@dataclass
class EchoWillow(Tree):
    """Bioluminescent, psy-reactive. Imaginary."""
    name: str = "Echo Willow"
    foliage_color: str = "iridescent"
    resonance_factor: float = 1.8
    golden_ratio_influence: float = 0.8
    is_imaginary: bool = True
    tags: List[str] = field(default_factory=lambda: ["plant", "natural", "psy", "imaginary"])