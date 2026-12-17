"""
Settings endpoints for RaceResult Web API.

Query names match the official Go client: one name uses `name`,
several names use a comma-separated `names` parameter.
"""

import json
from typing import Any, Dict, List


class Settings:
    """Read event settings. Writes stay on the official Go client."""

    def __init__(self, event_api):
        self.event_api = event_api

    def get(self, *names: str) -> Dict[str, Any]:
        if not names:
            return {}
        if len(names) == 1:
            params = {"name": names[0]}
        else:
            params = {"names": ",".join(names)}
        response = self.event_api.get("settings/getsettings", params)
        data = json.loads(response.decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("settings/getsettings did not return an object")
        return data

    def get_value(self, name: str) -> Any:
        return self.get(name).get(name)

    def names_by_prefix(self, prefix: str) -> List[str]:
        response = self.event_api.get("settings/settingnamesbyprefix", {"prefix": prefix})
        data = json.loads(response.decode("utf-8"))
        if not isinstance(data, list):
            raise ValueError("settings/settingnamesbyprefix did not return a list")
        return [str(name) for name in data]
