#world.scenarios.tc5_data.py


"""Static tc5 scenario data. No imports from other tc5 modules."""

TC5_READERS = [
    ("DullReader",       8,  5),#role, intelligence, psy
    ("AverageReader",   11,  8),
    ("SharpReader",     13, 10),
    ("BrilliantReader", 15, 12),
    ("PsyReader",       13, 18),
]

READER_BOOK_MAP = {
    "DullReader":      "The First Landing: A Colony History",
    "AverageReader":   "Unexplained Structures of the Eastern Reaches",
    "SharpReader":     "The Resonance Codex",
    "BrilliantReader": "Civic Life in the Colony",
    "PsyReader":       "Tuning the Aether",
}
""" PsyReader's book still emits {"psy": 0.29} into the field — so psy is still a vibe channel
at the field level; it just no longer maps into the narrative 4-space. That's fine and '
'arguably cleaner: psy-vibe is perceived but has no narrative-vector direction until you'
' decide what it should push toward. Leave it unmapped for now — ambience_to_vector already'
' skips vibes not in VIBE_VECTORS, so it's silently dropped from the vector but kept in dominant_vibes """