from typing import Dict, List, Tuple

from fastapi import APIRouter, status
from sqlmodel import select

from api.data_models import AgentAddForm, AgentInformation
from models import Agent, Country, get_session

router = APIRouter(prefix="/agent")


@router.post("/add", status_code=status.HTTP_201_CREATED)
def add_agent(agent_form: AgentAddForm):
    session = get_session()
    agent = Agent(
        branch_id=agent_form.branch_id,
        agent_name=agent_form.agent_name,
    )

    session.add(agent)
    session.commit()
    return {"message": "agent successfully created"}


@router.get(
    "/list",
    status_code=status.HTTP_200_OK,
)
def list_agents():
    session = get_session()
    countries = session.exec(select(Country))

    data = {}
    for country in countries.all():
        data[country.name] = {}
        for zone in country.zones:
            data[country.name][zone.name] = {}
            for region in zone.regions:
                data[country.name][zone.name][region.name] = {}
                for branch in region.branches:
                    data[country.name][zone.name][region.name][branch.name] = {
                        "branch_id": branch.id,
                        "agents": [],
                    }
                    for agent in branch.agents:
                        data[country.name][zone.name][region.name][branch.name][
                            "agents"
                        ].append((agent.agent_name, agent.id))

    return data
