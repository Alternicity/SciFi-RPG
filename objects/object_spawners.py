#objects.object_spawners.py
from objects.object_data import STATUE_THEMES
from objects.InWorldObjects import Statue
import random

MATERIAL_MODIFIERS = {
    "stone": 1.0, "marble": 1.1, "granite": 1.2, "bronze": 1.15,
    "gold": 1.3, "jade": 1.2,
}

def spawn_statue(theme: str = "contemplation", material: str | None = None) -> Statue:
    spec = STATUE_THEMES[theme]
    if material is None:
        material = random.choice(spec["materials"])
    statue = Statue(material=material, theme=theme)
    mod = MATERIAL_MODIFIERS.get(material, 1.0)
    
    """ The mod local is cosmetic but makes the multiplication 
    read as "one modifier applied to all channels." """

    statue.base_ambience = {k: v * mod for k, v in spec["base_ambience"].items()}
    statue.symbolism = spec["symbolism"] + [theme]
    return statue

    
