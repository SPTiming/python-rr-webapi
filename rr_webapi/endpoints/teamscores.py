"""
TeamScores endpoints for RaceResult Web API
"""

import json
from typing import Any, Dict, List, Union

from ..types import TeamScore


class TeamScores:
    """Contains all API endpoints regarding team scores"""

    def __init__(self, event_api):
        self.event_api = event_api

    def get(self) -> List[TeamScore]:
        response = self.event_api.get("teamscores/get", None)
        data = json.loads(response.decode("utf-8"))
        return [TeamScore.from_dict(item) for item in data]

    def get_one(self, team_score_id: int) -> TeamScore:
        response = self.event_api.get("teamscores/get", {"id": team_score_id})
        data = json.loads(response.decode("utf-8"))
        if not data:
            raise ValueError("team score not found")
        return TeamScore.from_dict(data[0])

    def delete(self, team_score_id: int) -> None:
        self.event_api.get("teamscores/delete", {"id": team_score_id})

    def save(self, item: Union[TeamScore, Dict[str, Any]]) -> None:
        payload = item.to_dict() if isinstance(item, TeamScore) else item
        self.event_api.post("teamscores/save", None, payload)
