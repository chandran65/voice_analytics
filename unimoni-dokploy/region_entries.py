import os

from dotenv import load_dotenv
load_dotenv()

from models import Agent, Branch, Country, Region, Zone, get_session

session = get_session()


def commit_session_and_get_id(session, obj):
    session.add(obj)
    session.commit()
    session.refresh(obj)
    return obj.id


data = {
    "East India": {
        "West Bengala": {
            "Bhubaneshwar 1": ["F"],
            "Bhubaneshwar": ["G"],
            "Kalyani": ["D"],
            "Park Circus": ["E"],
        }
    },
    "North India": {
        "Punjab 1": {
            "Chandigarh": ["Z"],
            "Jalandhar": ["AA"],
            "Ludhiana": ["AB"],
        }
    },
    "North Kerala": {
        "Thrissur": {
            "Kannur Main": ["A"],
            "Palakkad": ["B"],
            "Tellicherry": ["C"],
        }
    },
    "South TN": {
        "Thirunelveli": {
            "Marthandam": ["Q"],
            "Sivakasi": ["R"],
            "Thenkasi": ["S"],
            "Thirunelveli": ["K"],
        }
    },
    "West India": {
        "Gujarat": {"Anand Gujarati": ["I"], "Bhuj Gujarati": ["J"]},
        "Mumbai": {
            "Kolhapur - Marathi": ["K"],
            "Malad Marathi": ["L"],
            "Thane - Marathi": ["M"],
        },
    },
    "AP & T": {
        "Hyderbad": {
            "Disukhnagar": ["N"],
            "Liberty": ["O"],
            "Vansthalipuram": ["P"],
        }
    },
    "Karnataka": {
        "Banglore": {
            "Manglore": ["T"],
            "Marthahalli": ["U"],
            "MG Road": ["V"],
        }
    },
    "North TN": {
        "Chennai": {
            "Adayar": ["W"],
            "Mount Road": ["X"],
            "Pallavaram": ["Y"],
        }
    },
    "South Kerala": {
        "Thiruvalla": {
            "Pathanamthitta": ["F"],
            "Pattom": ["G"],
            "Vazhuthakkad": ["H"],
        }
    },
}


c = Country(name="India")
c_id = commit_session_and_get_id(session, c)
assert c_id is not None

for zone, regions in data.items():
    zone_obj = Zone(name=zone, country_id=c_id)
    zone_id = commit_session_and_get_id(session, zone_obj)
    assert zone_id is not None
    for region, branches in regions.items():
        region_obj = Region(name=region, zone_id=zone_id)
        region_id = commit_session_and_get_id(session, region_obj)
        assert region_id is not None
        for branch, agents in branches.items():
            branch_obj = Branch(name=branch, region_id=region_id)
            branch_id = commit_session_and_get_id(session, branch_obj)
            assert branch_id is not None
            for agent in agents:
                agent_obj = Agent(agent_name=agent, branch_id=branch_id)
                agent_id = commit_session_and_get_id(session, agent_obj)
