from typing import Dict, List

from pydantic import BaseModel


class AgentAddForm(BaseModel):
    agent_name: str
    branch_id: int


class AgentInformation(BaseModel):
    country: str
    zone: str
    region: str
    branch: str
    agent_name: str
