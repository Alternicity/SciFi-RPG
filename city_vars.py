#city_vars.py

#File to hold a class and object creation code to make accesible variables for other files to easily access
#get_game_state() is not a hack in a negative sense — it’s a service locator pattern

#"Resolve core references like region inside constructors using get_game_state() — but make sure upstream code
#  never hands it None accidentally."

MAX_CIVILIANS_PER_LOCATION = 5
CIVILIANS_PER_REGION = 15
SHOP_PATRONS_MIN = 2
SHOP_PATRONS_MAX = 4
HOMELESS_RATE = 0.05  # 5%

class GameState:
    def __init__(self):
        GAME_MODE_PLAYER = "player"
        GAME_MODE_SIMULATION = "simulation"

        self.game_mode = GAME_MODE_PLAYER
        self.hour = 0 # 1 hour
        self.day = 1

        #now obsolete architecture.
        """ self.primary = None 
        self.secondary = None

        self.civilian_worker = None
        self.civilian_waitress = None
        self.civilian_liberty = None
        self.civilian_passive = None """

        #Recommendation (later): Remove individual fields and rely on debug_npcs only
        self.debug_vitals_displayed = set()

        self.show_background_debug = False
        #or make civilian_background just be a background npc, just placed in the cafe

        self.reserved_homes = {}
        self.scenarios = []#tcx
        self.state = None
        self.civilians = []
        self.families = []
        self.extant_family_names = []

        #self.all_employees =  {}
        self.employed_npcs = set()

        self.gangs = []
        self.all_street_gangs = []
        self.corporations = []

        #test fixture state
        self.test_world = {

            "region": None,
            "cafe": None,
            "nightclub": None,
            "gang": None,
            "hq": None,
            "park": None,
            "luna_sanctum": None,
        }

        self.debug_npcs = {}
        self.test_factions = {
            "gangs": {},
            "corporations": {}
        }
        self.test_locations = {}# I think it will need this
        #Should it be a dictionary, for region/location pairs?



        self.active_social_groups = []

        self.all_powerplants = []
        self.powered_locations = []

        self.homes = [] #might need populating
        self.homeless = []

        self.public_places = [] #might need populating
        self.all_regions = []
        self.all_locations = []
        self.factions = [] #is not used
        self.all_characters = [] #Honestly I am not sure if this is populated
        self.all_civilians = []
        self.state_staff = []
        self.corp_hqs = []
        self.player_character = None
        self.orphans = []

        self.all_babes = []
        self.all_VIPs = []#needs populating
        self.all_assassins = []
        self.all_gang_bosses = []

        self.all_readers = []

        self.factionless = None

        self.downtown_gangs = []
        self.northville_gangs = []
        self.easternhole_gangs = []
        self.westborough_gangs = []
        self.southville_gangs = []
        self.downtown_corps = []
        self.northville_corps = []
        self.easternhole_corps = []
        self.westborough_corps = []
        self.southville_corps = []
        self.municipal_buildings = {}  # Format: {region_name: MunicipalBuilding}
        self.all_shops = []
        #placeholders
        hiring  =  {} #employers with job vacancies. Employer/character class wanted
        recruiting =  {} # gangs with vacancies to fill. Gang/type character wanted
        CHEAP_MEAL_COST = 5

    @property
    def tick(self):
        # TEMPORARY alias for legacy code
        return self.hour

    def advance_hour(self):
        self.hour = (self.hour + 1) % 24
        if self.hour == 0:
            self.day += 1

    def should_display_npc(self, npc):
        
        if npc is None:
            return False

        if npc in self.debug_npcs.values():
            return True

        if self.show_background_debug:
            return True

        return False



    def set_state(self, state):
        self.state = state #State object is initialized as State, but that becomes undefined here

    def add_employee(self, faction_name, employee):
        if faction_name not in self.all_employees:
            self.all_employees[faction_name] = []  # Initialize list if faction not present
        self.all_employees[faction_name].append(employee)


    def add_civilian(self, civilian):
        self.civilians.append(civilian) #note there is also a GeneralPopulation faction, used to make some code work

    def add_gang(self, gang):
        self.gangs.append(gang)

    def add_corporation(self, corporation):
        self.corporations.append(corporation)
        self.factions.append(corporation)

    def add_state_staff(self, staff_member):
        self.state_staff.append(staff_member)

    
    def get_day_phase(self):
        hour = self.tick % 24

        if 5 <= hour < 7:
            return "Dawn"
        elif 7 <= hour < 10:
            return "Mid Morning"
        elif 10 <= hour < 13:
            return "Midday"
        elif 13 <= hour < 17:
            return "Afternoon"
        elif 17 <= hour < 20:
            return "Evening"
        elif 20 <= hour < 23:
            return "Night"
        elif 23 <= hour or hour < 5:
            return "Pre-Dawn"
    
