# world.books.py

from dataclasses import dataclass, field
from typing import List, Optional
from objects.InWorldObjects import ObjectInWorld, Toughness, Size, ItemType


#the first non-psy/precursor book will exercise the fallback path and possibly reveal a template gap.

#Check whether semantic["social"] is a list or a single SocialMemory — if it's a single object, 
# query_memory_by_tags may be misbehaving for that category.
@dataclass
class Book(ObjectInWorld):
    title: str = "Untitled"
    author: str = "Unknown"
    subject_tags: List[str] = field(default_factory=list)
    knowledge_type: str = "general"  # "history", "science", "fiction", "forbidden"
    is_redacted: bool = False         # some books have pages torn out
    psy_resonance: float = 0.0        # books that affect psy-sensitive npcs
    reading_difficulty: int = 1       # 1-10, affects time_to_read
    colour: str = "black"

    def __post_init__(self):
        ObjectInWorld.__init__(
            self,
            name=self.title,
            item_type=ItemType.INFO_OBJECT,  # or add BOOK to ItemType enum
            size=Size.SMALL,
            toughness=Toughness.NORMAL,
            price=5,
            blackmarket_value=2,
        )
        """ Should we: use super().__init__(...) instead 
        of ObjectInWorld.__init__(self, ...). Same behavior, correct MRO, more future-proof? """

    @property
    def tags(self):
        return ["book", "readable", "info_object"] + self.subject_tags

    def get_knowledge_payload(self):
        """What an NPC learns from reading this."""
        return {
            "title": self.title,
            "author": self.author,
            "knowledge_type": self.knowledge_type,
            "subject_tags": self.subject_tags,
            "psy_resonance": self.psy_resonance,
        }

    def _postprocess_percept(self, data, observer):

        data["colour"] = self.colour

        return data

    def get_ambient_effect(self):
        if self.psy_resonance and self.psy_resonance > 0:
            return {"psy": self.psy_resonance * 0.1}
        return {}
    """Additional ambience beyond base_ambience. The base class seeds
    from base_ambience before adding this — do NOT re-read base_ambience
    here (double-count). Override to return only the dynamic contribution."""