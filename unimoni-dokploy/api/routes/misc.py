from typing import Dict, List, Tuple

from fastapi import APIRouter, status
from sqlmodel import select

from models import Country, get_session

router = APIRouter(prefix="/misc")


@router.get(
    "/branches/list",
    response_model=Dict[str, Dict[str, Dict[str, List[Tuple[int, str]]]]],
    status_code=status.HTTP_200_OK,
)
def list_branches():
    session = get_session()
    countries = session.exec(select(Country))

    data = {}
    for country in countries.all():
        data[country.name] = {}
        for zone in country.zones:
            data[country.name][zone.name] = {}
            for region in zone.regions:
                data[country.name][zone.name][region.name] = []
                for branch in region.branches:
                    data[country.name][zone.name][region.name].append(
                        (branch.id, branch.name)
                    )

    return data
