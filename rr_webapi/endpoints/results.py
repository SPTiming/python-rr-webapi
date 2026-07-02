"""
Results API endpoints for RaceResult Web API
"""

import json
from typing import Any, Dict, List, Union

from ..types import Result


class Results:
    """Contains all API endpoints regarding special results"""

    def __init__(self, event_api):
        self.event_api = event_api

    def get(
        self,
        name: str = "",
        only_formulas: bool = False,
        only_no_formulas: bool = False,
    ) -> List[Dict[str, Any]]:
        params = {
            "name": name,
            "onlyFormulas": only_formulas,
            "onlyNoFormulas": only_no_formulas,
        }
        response = self.event_api.get("results/get", params)
        return json.loads(response.decode("utf-8"))

    def get_one(self, result_id: int) -> Dict[str, Any]:
        response = self.event_api.get("results/get", {"id": result_id})
        return json.loads(response.decode("utf-8"))

    def delete(self, result_id: int) -> None:
        self.event_api.get("results/delete", {"id": result_id})

    def save(self, items: List[Union[Result, Dict[str, Any]]]) -> None:
        payload = []
        for item in items:
            if isinstance(item, Result):
                payload.append(item.to_dict())
            else:
                payload.append(item)
        self.event_api.post("results/save", None, payload)
