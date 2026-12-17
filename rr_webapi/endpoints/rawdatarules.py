"""
Raw data rule reads for RaceResult Web API.

`id` and `resultID` are always sent, including zero, matching the official Go client.
"""

import json
from typing import Any, Dict, List


class RawDataRules:
    def __init__(self, event_api):
        self.event_api = event_api

    def get(self, rule_id: int = 0, result_id: int = 0) -> List[Dict[str, Any]]:
        response = self.event_api.get(
            "rawdatarules/get",
            {"id": rule_id, "resultID": result_id},
        )
        data = json.loads(response.decode("utf-8"))
        if not isinstance(data, list):
            raise ValueError("rawdatarules/get did not return a list")
        return data
