"""
Rankings endpoints for RaceResult Web API
"""

import json
from typing import Any, Dict, List, Union

from ..types import Ranking


class Rankings:
    """Contains all API endpoints regarding rankings"""

    def __init__(self, event_api):
        self.event_api = event_api

    def get(self) -> List[Ranking]:
        response = self.event_api.get("ranks/get", None)
        data = json.loads(response.decode("utf-8"))
        return [Ranking.from_dict(item) for item in data]

    def get_one(self, rank_id: int) -> Ranking:
        response = self.event_api.get("ranks/get", {"id": rank_id})
        data = json.loads(response.decode("utf-8"))
        return Ranking.from_dict(data)

    def delete(self, rank_id: int) -> None:
        self.event_api.get("ranks/delete", {"id": rank_id})

    def save(self, items: List[Union[Ranking, Dict[str, Any]]]) -> List[int]:
        payload = []
        for item in items:
            if isinstance(item, Ranking):
                payload.append(item.to_dict())
            else:
                payload.append(item)
        response = self.event_api.post("ranks/save", None, payload)
        if not response:
            return []
        return list(json.loads(response.decode("utf-8")))
