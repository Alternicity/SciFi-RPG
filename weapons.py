#weapons.py

from objects.InWorldObjects import ObjectInWorld, Size, Toughness, ItemType
import logging

valid_items = [
    "Pistol", "SMG", "Rifle", "Shotgun", 
    "Sword", "Knife", "Club", "Electrobaton"
]

#Weapon is also an abstract class, then attributes like damage_points and legality should indeed be defined 
#at the level of the most specific concrete classes that directly need them
class Weapon(ObjectInWorld):
    is_concrete = False
    def __init__(self, name, toughness, price, size, blackmarket_value, damage_points, legality, damage, intimidation=1):
        super().__init__(name=name, toughness=toughness, item_type=ItemType.WEAPON, size=size, blackmarket_value=blackmarket_value, price=price, damage_points=damage_points, legality=legality)
        self.damage = damage
        self.intimidation = intimidation  # Base intimidation factor
        self.name = name
        self.user = None        # Currently wielding the weapon
        self.history = []  # List of (character, event_type, timestamp)
        self.is_weapon = True
        self.base_ambience = {"danger": 0.1}
    @property
    def tags(self):
        return super().tags + ["weapon"]

    def assign_user(self, character):
        self.user = character
        logging.info(f"{character.name} is now using {self.name}")

    

#RangedWeapon is also an abstract class, then attributes like damage_points and legality should indeed be defined 
#at the level of the most specific concrete classes that directly need them
class RangedWeapon(Weapon):
    is_concrete = False
    def __init__(self, name, toughness, price, size, blackmarket_value, damage_points, legality, damage, range, ammo, intimidation=3):
        super().__init__(name=name, toughness=toughness, price=price, size=size, blackmarket_value=blackmarket_value, damage_points=damage_points, legality=legality, damage=damage, intimidation=intimidation)
        self.range = range
        self.ammo = ammo

    @property
    def tags(self):
        return super().tags + ["ranged", "ranged_weapon"]
#MeleeWeapon is also an abstract class, then attributes like damage_points and legality should indeed be defined 
#at the level of the most specific concrete classes that directly need them
class MeleeWeapon(Weapon):
    is_concrete = False
    def __init__(self, name, toughness, price, size, damage, blackmarket_value=50, damage_points=10, legality=True, intimidation=2):
        super().__init__(name=name, toughness=toughness, price=price, size=size, blackmarket_value=blackmarket_value, damage_points=damage_points, legality=legality, damage=damage, intimidation=intimidation)
    
    @property
    def tags(self):
        return super().tags + ["melee", "melee_weapon"]
    
#only concrete, fully implementable classes have the damage_points
#and legality attributes.
#Any object that represents something that could potentially break or
#degrade over time should have damage_points.
#Weapons will need both damage (the amount of 
#damage they deal in combat) and damage_points

class Pistol(RangedWeapon):
    is_concrete = True
    def __init__(self, price=500, quantity=1, ammo=12, legality=True): 
        super().__init__(
            name="Pistol",
            toughness=Toughness.NORMAL,
            price=price,

            size=Size.ONE_HANDED,
            blackmarket_value=150,
            damage_points=10,
            legality=legality,
            damage=10,
            range=50,
            ammo=ammo,
            intimidation=7
        )
        self.owner = None#We can remove owner from weapon classes, unless used in percept text. Old comment
        self.human_readable_id = "Unowned-Pistol"#this entry is showing up in the gui, but I couldnt find any reference
        #to human_readable_id in gui code. 

        #removed along with the change to OBjectInWorld.get_percept_data.data was introduced
        """ def get_percept_data(self, observer=None):
            return super().get_percept_data(observer) """


        """ def get_percept_data(self, observer=None):

            data = super().get_percept_data(observer)

            return data """



    """ def get_percept_data(self, observer=None):
        data = super().get_percept_data(observer)
        data.update ({#inherit the base data, then override or add a few fields
            "name": self.name,
            "description": self.name,
            "type": self.__class__.__name__,
            "origin": self,
            "urgency": 1,
            "source": None,
            "salience": 8,
            "tags": self.tags,
            "size": getattr(self, "size", None),
        })

        return data """

    @property
    def tags(self):
        return super().tags + ["pistol"]
        #does this need to be called for pistol instances to have tags?
    
        
    
    
#You can abstract this into a helper method later, but this is a good explicit start.
#This allows the object to generate percepts from the perspective of the observer.

class SMG(RangedWeapon):
    is_concrete = True  # An concrete class will create objects and have more attributes
    def __init__(self):
        # Pass the right parameters to the parent constructor
        super().__init__(
            name="SMG",
            toughness=Toughness.NORMAL,
            damage_points=15,
            legality=False,
            value=250,
            size=Size.TWO_HANDED,
            damage=25,
            ammo=30,
            range=50,
            intimidation=10
        )
        self.blackmarket_value = 500  # Set blackmarket_value directly in SMG
        self.item_type = "weapon"

    def get_percept_data(self, observer=None):
        tags = ["weapon", "SMG", "ranged"]
        return {
            "description": f"{self.name}",
            "type": self.__class__.__name__,
            "origin": self,
            "item_type": self.item_type,
            "value": self.price,
            "tags": tags,
            "danger": self.intimidation,
            "size": self.size.value if hasattr(self, "size") else None
        }
    
class Rifle(RangedWeapon):
    is_concrete = True  # An concrete class will create objects and have more attributes
    def __init__(self, value=200, legality=True):
        super().__init__(
            name="Rifle",
            toughness=Toughness.NORMAL,
            legality=legality,
            value=value,
            size=Size.TWO_HANDED,  # size is now passed here
            damage=25,  # Damage for the Rifle
            ammo=30,
            charge=0,
            range=200,
            intimidation=13
        )
        self.value = value
        self.legality = legality
        self.item_type = "weapon"

    def get_percept_data(self, observer=None):
        tags = ["weapon", "rifle", "ranged"]
        return {
            "description": f"{self.name}",
            "type": self.__class__.__name__,
            "origin": self,
            "item_type": self.item_type,
            "value": self.price,
            "tags": tags,
            "danger": self.intimidation,
            "size": self.size.value if hasattr(self, "size") else None
        }

class Shotgun(RangedWeapon):
    is_concrete = True  # An concrete class will create objects and have more attributes
    def __init__(self, value=250, legality=True):
        super().__init__(
            name="Shotgun",
            toughness=Toughness.NORMAL,
            legality=legality,
            value=value,
            size=Size.TWO_HANDED,  # size is now passed here
            damage=30,  # Damage for the Shotgun
            ammo=8,
            charge=0,
            range=40,
            intimidation=13
        )
        self.value = value
        self.legality = legality
        self.item_type = "weapon"

    def get_percept_data(self, observer=None):
        tags = ["weapon", "shotgun", "ranged"]
        return {
            "description": f"{self.name}",
            "type": self.__class__.__name__,
            "origin": self,
            "item_type": self.item_type,
            "value": self.price,
            "tags": tags,
            "danger": self.intimidation,
            "size": self.size.value if hasattr(self, "size") else None
        }

class Sword(MeleeWeapon):
    is_concrete = True  # An concrete class will create objects and have more attributes
    def __init__(self, value=150, legality=True):
        super().__init__(
            name="Sword",
            toughness=Toughness.DURABLE,
            legality=legality,
            value=value,
            size=Size.ONE_HANDED,  # size is now passed here
            damage=15,  # Damage for the Sword
            charge=0,
            intimidation=4
        )
        self.value = value
        self.legality = legality
        self.item_type = "weapon"

    def get_percept_data(self, observer=None):#this will get removed in favour of the newer _postprocess_percept
        tags = ["weapon", "sword"]
        return {
            "description": f"{self.name}",
            "type": self.__class__.__name__,
            "origin": self,
            "item_type": self.item_type,
            "value": self.price,
            "danger": self.intimidation,
            "size": self.size.value if hasattr(self, "size") else None
        }

class Knife(MeleeWeapon):
    is_concrete = True  # An concrete class will create objects and have more attributes
    def __init__(self, price=50, legality=True):
        super().__init__(
            name="Knife",
            toughness=Toughness.DURABLE,
            price=price,
            size=Size.ONE_HANDED,  # size is now passed here
            damage=8,  # ATTN
            blackmarket_value=30,
            damage_points=5,#ATTN
            legality=legality,

            intimidation=3
        )
        self.price = price
        self.legality = legality
        self.item_type = "weapon"
        #self.human_readable_id = f"{owner}'s Knife" if owner else "Unowned Knife"
        #broken now, remove human_readable_id
    
    def get_percept_data(self, observer=None):
        tags = ["weapon", "knife"]
        return {
            "description": f"Knife ({self.human_readable_id})",
            "type": self.__class__.__name__,
            "origin": self,
            "value": self.price,
            "danger": self.intimidation,
            "item_type": self.item_type,
            "size": self.size.value if hasattr(self, "size") else None
        }

class Club(MeleeWeapon):
    is_concrete = True  # An concrete class will create objects and have more attributes
    def __init__(self, value=70, legality=True):
        super().__init__(
            name="Club",
            toughness=Toughness.DURABLE,
            legality=legality,
            value=value,
            size=Size.ONE_HANDED,  # size is now passed here
            damage=12,  # Damage for the Club
            intimidation=3
        )
        self.value = value
        self.legality = legality
        self.item_type = "weapon"

    def get_percept_data(self, observer=None):
        tags = ["weapon", "club"]
        return {
            "description": f"{self.name}",
            "type": self.__class__.__name__,
            "origin": self,
            "item_type": self.item_type,
            "value": self.price,
            "danger": self.intimidation,
            "size": self.size.value if hasattr(self, "size") else None
        }


class Electrobaton(MeleeWeapon):
    is_concrete = True  # An concrete class will create objects and have more attributes
    def __init__(self, value=70, legality=True):
        super().__init__(
            name="Electrobaton",
            toughness=Toughness.DURABLE,
            legality=legality,
            value=value,
            size=Size.ONE_HANDED,  # size is now passed here
            damage=12,  # Damage for the Club
            charge=0,
            intimidation=5
        )
        self.value = value
        self.legality = legality
        self.item_type = "weapon"

    def get_percept_data(self, observer=None):
        tags = ["weapon", "electrobaton"]
        return {
            "description": f"{self.name}",
            "type": self.__class__.__name__,
            "origin": self,
            "item_type": self.item_type,
            "value": self.price,
            "danger": self.intimidation,
            "size": self.size.value if hasattr(self, "size") else None
        }