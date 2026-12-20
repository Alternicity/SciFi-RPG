#objects.object_data.py

STATUE_THEMES = {
    "contemplation": {
        "base_ambience": {"contemplation": 0.4, "stillness": 0.3},
        "symbolism": ["stillness", "legacy"],
        "materials": ("stone", "marble"),
    },
    "monument": {
        "base_ambience": {"power": 0.5, "order": 0.3, "danger": 0.2},
        "symbolism": ["authority", "permanence"],
        "materials": ("granite", "bronze"),
    },
    "memorial": {
        "base_ambience": {"memory": 0.5, "stillness": 0.3, "grief": 0.2},
        "symbolism": ["remembrance", "loss"],
        "materials": ("marble", "stone"),
    },
    "sacred": {
        "base_ambience": {"peace": 0.4, "clarity": 0.3, "mystery": 0.2},
        "symbolism": ["devotion", "transcendence"],
        "materials": ("gold", "jade", "stone"),
    },
}

