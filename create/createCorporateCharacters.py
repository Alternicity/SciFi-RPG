#create.createCorporateCharacters.py
#do not import this file: character_creation_funcs.py
import random

#from characters import CEO, Manager, CorporateSecurity, CorporateAssasin, Employee, Accountant

#from location.locations import HQ
from create.create_character_names import create_name
from motivation.motivation import MotivationManager
from motivation.motivation_presets import MotivationPresets
from motivation.motivation_init import initialize_motivations
from status import CharacterStatus, FactionStatus, StatusLevel
from base.character import Character
from character_components.inventory_component import InventoryComponent
from character_mind import Mind, Curiosity
from tasks.tasks import TaskManager
from memory.social.social_memory import SocialMemory
from employment.employee import EmployeeProfile
from world.scenarios.economy.setup_normal_economy import register_employee

from character_components.observation_component import ObservationComponent
from augment.augment_character import augment_character
from create.create_game_state import get_game_state
game_state = get_game_state()
from create.create_personality import create_personality

def create_corporation_characters(faction, factions):
    from location.locations import HQ
    """
    Creates characters for a corporate faction.

    :param faction: The faction for which characters are being created.
    :param factions: A list of all factions, needed to identify corporations.
    :return: A list of character instances for this faction.
    The function only creates characters for the passed-in faction, even though 
    the factions list is available—it is not iterating over all corporations, just 
    validating or checking against the list if needed.
    If in the future you want to iterate through all corporations, that should 
    happen in the orchestration function like create_all_characters() — not here
    """

    if faction.type != "corporation":
        raise ValueError(f"Faction {faction.name} is not a corporation.")
    if factions is None:
        raise ValueError("Factions list is required for corporation character generation.")

    from faction import Corporation #not accessed
    characters = []

    # Locate HQ belonging to this faction
    corp_hqs = [
        loc for loc in faction.region.locations
        if isinstance(loc, HQ) and loc.faction == faction
    ]
    corp_hq = corp_hqs[0] if corp_hqs else None

    # Create CEO
    from characters import CEO
    status = CharacterStatus()
    status.set_status("public", FactionStatus(StatusLevel.HIGH, "CEO"))
    
    race = random.choice(Character.VALID_RACES)
    sex = random.choice(Character.VALID_SEXES)
    first_name, family_name, full_name = create_name(race, sex)

    ceo = CEO(
        name=full_name,
        first_name=first_name,
        family_name=family_name,
        race=race,
        sex=sex,
        faction=faction,
        region=faction.region,
        home_region=faction.region,
        location=corp_hq,
        
        status=status
    )
    faction.add_CEO(ceo)
    characters.append(ceo)
    faction.region.characters_there.append(ceo)
    game_state.all_characters.append(ceo)

    ceo.mind = Mind(owner=ceo, capacity=ceo.intelligence)
    augment_character(ceo)
    ceo.curiosity = Curiosity(base_score=ceo.intelligence // 2)
    ceo.task_manager = TaskManager(ceo)
    ceo.employment = EmployeeProfile()

    ceo.personality = create_personality(ceo)
    ceo.social_memory = SocialMemory(ceo)

    #initialize_motivations(ceo, ceo.motivations)
    initialize_motivations(ceo, passed_motivations=[("idle", 1)])

    ceo.inventory_component = InventoryComponent(ceo)
    ceo.observation_component = ObservationComponent(owner=ceo)
    family_name = ceo.family_name
    if family_name not in game_state.extant_family_names:
        game_state.extant_family_names.append(family_name)

    # Create Managers
    from characters import Manager
    for _ in range(random.randint(2, 3)):
        status = CharacterStatus()
        status.set_status("public", FactionStatus(StatusLevel.MID, "Manager"))
        race = random.choice(Character.VALID_RACES)
        sex = random.choice(Character.VALID_SEXES)
        first_name, family_name, full_name = create_name(race, sex)

        manager = Manager(
            name=full_name,
            first_name=first_name,
            family_name=family_name,
            race=race,
            sex=sex,
            faction=faction,
            region=faction.region,
            home_region=faction.region,
            location=corp_hq,
            
            status=status
        )
        faction.add_manager(manager)
        characters.append(manager)
        faction.region.characters_there.append(manager)
        game_state.all_characters.append(manager)

        manager.mind = Mind(owner=manager, capacity=manager.intelligence)
        augment_character(manager)
        manager.curiosity = Curiosity(base_score=manager.intelligence // 2)
        manager.task_manager = TaskManager(manager)
        manager.employment = EmployeeProfile()

        manager.personality = create_personality(manager)
        manager.social_memory = SocialMemory(manager)

        initialize_motivations(manager, passed_motivations=[("idle", 1)])
        manager.inventory_component = InventoryComponent(manager)
        manager.observation_component = ObservationComponent(owner=manager)
        family_name = manager.family_name
        if family_name not in game_state.extant_family_names:
            game_state.extant_family_names.append(family_name)

    # Regular Employees
    from characters import Civilian#was Employee, now we are using class Civilian
    for _ in range(random.randint(3, 6)):
        status = CharacterStatus()
        status.set_status("public", FactionStatus(StatusLevel.LOW, "Employee"))
        race = random.choice(Character.VALID_RACES)
        sex = random.choice(Character.VALID_SEXES)
        first_name, family_name, full_name = create_name(race, sex)

        employee = Civilian(#was Employee
            name=full_name,
            first_name=first_name,
            family_name=family_name,
            race=race,
            sex=sex,
            faction=faction,
            region=faction.region,
            home_region=faction.region,
            location=corp_hq,
            
            status=status
        )
        faction.add_employee(employee)
        characters.append(employee)
        faction.region.characters_there.append(employee)
        game_state.all_characters.append(employee)

        employee.employment = EmployeeProfile()#Must be configured
        register_employee(employee)

        employee.mind = Mind(owner=employee, capacity=employee.intelligence)

        employee.personality = create_personality(employee)
        employee.social_memory = SocialMemory(employee)

        augment_character(employee)
        employee.curiosity = Curiosity(base_score=employee.intelligence // 2)
        employee.task_manager = TaskManager(employee)
        employee.employment = EmployeeProfile()
        initialize_motivations(employee, passed_motivations=[("idle", 1)])
        employee.inventory_component = InventoryComponent(employee)
        employee.observation_component = ObservationComponent(owner=employee)
        family_name = employee.family_name
        if family_name not in game_state.extant_family_names:
            game_state.extant_family_names.append(family_name)

    # Security
    from characters import CorporateSecurity
    for _ in range(random.randint(2, 4)):
        status = CharacterStatus()
        status.set_status("public", FactionStatus(StatusLevel.MID, "Guard"))
        race = random.choice(Character.VALID_RACES)
        sex = random.choice(Character.VALID_SEXES)
        first_name, family_name, full_name = create_name(race, sex)

        guard = CorporateSecurity(
            name=full_name,
            first_name=first_name,
            family_name=family_name,
            race=race,
            sex=sex,
            faction=faction,
            region=faction.region,
            home_region=faction.region,
            location=corp_hq,
            
            status=status
        )
        faction.add_security(guard)
        characters.append(guard)
        faction.region.characters_there.append(guard)
        game_state.all_characters.append(guard)

        guard.mind = Mind(owner=guard, capacity=guard.intelligence)

        guard.personality = create_personality(guard)
        guard.social_memory = SocialMemory(guard)

        augment_character(guard)
        guard.curiosity = Curiosity(base_score=guard.intelligence // 2)
        guard.task_manager = TaskManager(guard)
        guard.employment = EmployeeProfile()
        initialize_motivations(guard, passed_motivations=[("idle", 1)])
        guard.inventory_component = InventoryComponent(guard)
        guard.observation_component = ObservationComponent(owner=guard)
        family_name = guard.family_name
        if family_name not in game_state.extant_family_names:
            game_state.extant_family_names.append(family_name)


    # Accountants
    from characters import Accountant
    for _ in range(random.randint(1, 3)):
        status = CharacterStatus()
        status.set_status("public", FactionStatus(StatusLevel.MID, "Accountant"))
        race = random.choice(Character.VALID_RACES)
        sex = random.choice(Character.VALID_SEXES)
        first_name, family_name, full_name = create_name(race, sex)

        accountant = Accountant(
            name=full_name,
            first_name=first_name,
            family_name=family_name,
            race=race,
            sex=sex,
            faction=faction,
            region=faction.region,
            home_region=faction.region,
            location=corp_hq,
            
            status=status
        )
        faction.add_accountant(accountant)
        characters.append(accountant)
        faction.region.characters_there.append(accountant)
        game_state.all_characters.append(accountant)

        accountant.mind = Mind(owner=accountant, capacity=accountant.intelligence)

        accountant.personality = create_personality(accountant)
        accountant.social_memory = SocialMemory(accountant)

        augment_character(accountant)
        accountant.curiosity = Curiosity(base_score=accountant.intelligence // 2)
        accountant.task_manager = TaskManager(accountant)
        accountant.employment = EmployeeProfile()
        initialize_motivations(accountant, passed_motivations=[("idle", 1)])
        accountant.inventory_component = InventoryComponent(accountant)
        accountant.observation_component = ObservationComponent(owner=accountant)
        family_name = accountant.family_name
        if family_name not in game_state.extant_family_names:
            game_state.extant_family_names.append(family_name)

    # Corporate Assassins
    from characters import CorporateAssasin
    for _ in range(random.randint(1, 2)):
        status = CharacterStatus()
        status.set_status("public", FactionStatus(StatusLevel.MID, "Unclear"))
        race = random.choice(Character.VALID_RACES)
        sex = random.choice(Character.VALID_SEXES)
        first_name, family_name, full_name = create_name(race, sex)

        assassin = CorporateAssasin(
            name=full_name,
            first_name=first_name,
            family_name=family_name,
            race=race,
            sex=sex,
            faction=faction,
            region=faction.region,
            home_region=faction.region,
            location=corp_hq,
            
            status=status
        )
        characters.append(assassin)
        faction.region.characters_there.append(assassin)
        faction.add_assassin(assassin)
        game_state.all_characters.append(assassin)
        game_state.all_assassins.append(assassin)

        assassin.mind = Mind(owner=assassin, capacity=assassin.intelligence)

        assassin.personality = create_personality(assassin)
        assassin.social_memory = SocialMemory(assassin)

        augment_character(assassin)
        assassin.curiosity = Curiosity(base_score=assassin.intelligence // 2)
        assassin.task_manager = TaskManager(assassin)
        assassin.employment = EmployeeProfile()
        initialize_motivations(assassin, passed_motivations=[("idle", 1)])
        assassin.inventory_component = InventoryComponent(assassin)
        assassin.observation_component = ObservationComponent(owner=assassin)
        family_name = assassin.family_name
        if family_name not in game_state.extant_family_names:
            game_state.extant_family_names.append(family_name)
    return characters