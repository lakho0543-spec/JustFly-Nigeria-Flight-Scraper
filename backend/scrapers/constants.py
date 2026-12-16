from enum import Enum

class AirlineGroup(Enum):
    CRANE_AERO = "crane_aero"
    VIDECOM = "videcom"
    OVERLAND = "overland"
    VALUEJET = "valuejet"
    GREENAFRICA = "greenafrica"
    XEJET = "xejet"

class TripType(Enum):
    ONE_WAY = "one-way"
    ROUND_TRIP = "round-trip"

# REAL Airline Configurations - All 12 Nigerian Airlines
AIRLINES_CONFIG = [
    # Crane.aero group (5 airlines)
    {
        'key': 'airpeace',
        'name': 'Air Peace',
        'url': 'https://book-airpeace.crane.aero/ibe/search',
        'group': AirlineGroup.CRANE_AERO,
        'logo': '/airpeace.webp',
        'priority': 1,
        'requires_proxy': True,
        'requires_captcha': True,
        'timeout': 60,
    },
    {
        'key': 'arikair',
        'name': 'Arik Air',
        'url': 'https://arikair.crane.aero/ibe/search',
        'group': AirlineGroup.CRANE_AERO,
        'logo': '/arikair.svg',
        'priority': 2,
        'requires_proxy': False,
        'requires_captcha': True,
        'timeout': 45,
    },
    {
        'key': 'flyaero',
        'name': 'Aero Contractors',
        'url': 'https://flyaero.crane.aero/ibe/search',
        'group': AirlineGroup.CRANE_AERO,
        'logo': '/flyaero.png',
        'priority': 3,
        'requires_proxy': False,
        'requires_captcha': True,
        'timeout': 45,
    },
    {
        'key': 'ibomair',
        'name': 'Ibom Air',
        'url': 'https://book-ibomair.crane.aero/ibe/search',
        'group': AirlineGroup.CRANE_AERO,
        'logo': '/ibomair.svg',
        'priority': 4,
        'requires_proxy': False,
        'requires_captcha': True,
        'timeout': 45,
    },
    {
        'key': 'ngeagle',
        'name': 'NG Eagle',
        'url': 'https://book-ngeagle.crane.aero/ibe/search',
        'group': AirlineGroup.CRANE_AERO,
        'logo': '/ngeagle.svg',
        'priority': 5,
        'requires_proxy': False,
        'requires_captcha': True,
        'timeout': 45,
    },
    
    # Videcom group (4 airlines)
    {
        'key': 'maxair',
        'name': 'Max Air',
        'url': 'https://customer2.videcom.com/MaxAir/VARS/Public/CustomerPanels/requirementsBS.aspx',
        'group': AirlineGroup.VIDECOM,
        'logo': '/maxair.png',
        'priority': 6,
        'requires_proxy': False,
        'requires_captcha': True,
        'timeout': 40,
    },
    {
        'key': 'unitednigeria',
        'name': 'United Nigeria',
        'url': 'https://booking.flyunitednigeria.com/VARS/Public/CustomerPanels/requirementsBS.aspx',
        'group': AirlineGroup.VIDECOM,
        'logo': '/unitednigeria.png',
        'priority': 7,
        'requires_proxy': False,
        'requires_captcha': True,
        'timeout': 40,
    },
    {
        'key': 'ranoair',
        'name': 'Rano Air',
        'url': 'https://customer3.videcom.com/RanoAir/VARS/Public/CustomerPanels/requirementsBS.aspx',
        'group': AirlineGroup.VIDECOM,
        'logo': '/ranoair.jpg',
        'priority': 8,
        'requires_proxy': False,
        'requires_captcha': True,
        'timeout': 40,
    },
    {
        'key': 'xejet',
        'name': 'XeJet',
        'url': 'https://booking.xejet.com/VARS/public/CustomerPanels/requirementsBS.aspx',
        'group': AirlineGroup.XEJET,
        'logo': '/xejet.svg',
        'priority': 9,
        'requires_proxy': False,
        'requires_captcha': True,
        'timeout': 40,
    },
    
    # Other airlines (3 airlines)
    {
        'key': 'overland',
        'name': 'Overland Airways',
        'url': 'https://www.overlandairways.com/',
        'group': AirlineGroup.OVERLAND,
        'logo': '/overland.png',
        'priority': 10,
        'requires_proxy': False,
        'requires_captcha': False,
        'timeout': 45,
    },
    {
        'key': 'valuejet',
        'name': 'ValueJet',
        'url': 'https://flyvaluejet.com/booking',
        'group': AirlineGroup.VALUEJET,
        'logo': '/flyvaluejet.png',
        'priority': 11,
        'requires_proxy': False,
        'requires_captcha': False,
        'timeout': 45,
    },
    {
        'key': 'greenafrica',
        'name': 'Green Africa',
        'url': 'https://greenafrica.com',
        'group': AirlineGroup.GREENAFRICA,
        'logo': '/greenafrica.svg',
        'priority': 12,
        'requires_proxy': False,
        'requires_captcha': False,
        'timeout': 45,
    },
]

# Nigerian cities with airport codes
CITIES = [
    "Lagos (LOS)",
    "Abuja (ABV)",
    "Port Harcourt (PHC)",
    "Kano (KAN)",
    "Enugu (ENU)",
    "Calabar (CBQ)",
    "Benin City (BNI)",
    "Warri (QRW)",
    "Asaba (ABB)",
    "Owerri (QOW)",
    "Uyo (QUO)",
    "Yola (YOL)",
    "Maiduguri (MIU)",
    "Sokoto (SKO)",
    "Kaduna (KAD)",
    "Ilorin (ILR)",
    "Akure (AKR)",
    "Jos (JOS)",
    "Bauchi (BCU)",
    "Katsina (DKA)",
]