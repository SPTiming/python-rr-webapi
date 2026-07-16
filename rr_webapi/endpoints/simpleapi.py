"""
SimpleAPI endpoints for RaceResult Web API
"""

import json
from typing import Any, Dict, List, Optional, Union

from ..types import SimpleAPIItem, generate_simple_api_key


class SimpleAPI:
    """Contains all API endpoints regarding SimpleAPI configuration"""

    def __init__(self, event_api):
        self.event_api = event_api

    def get(self) -> List[SimpleAPIItem]:
        response = self.event_api.get("simpleapi/get", None)
        data = json.loads(response.decode("utf-8"))
        return [SimpleAPIItem.from_dict(item) for item in data]

    def save(self, items: List[Union[SimpleAPIItem, Dict[str, Any]]]) -> None:
        payload = []
        for item in items:
            if isinstance(item, SimpleAPIItem):
                payload.append(item.to_dict())
            else:
                payload.append(item)
        self.event_api.post("simpleapi/save", None, payload)

    def save_all(self, items: List[Union[SimpleAPIItem, Dict[str, Any]]]) -> None:
        payload = []
        for item in items:
            if isinstance(item, SimpleAPIItem):
                payload.append(item.to_dict())
            else:
                payload.append(item)
        self.event_api.post("simpleapi/saveall", None, payload)

    def delete(self, key: str) -> None:
        self.event_api.get("simpleapi/delete", {"key": key})

    def append_endpoint(
        self,
        url: str,
        label: str = "",
        key: str = "",
        disabled: bool = False,
    ) -> SimpleAPIItem:
        existing = self.get()
        new_item = SimpleAPIItem(
            key=key or generate_simple_api_key(),
            url=url,
            label=label,
            disabled=disabled,
        )
        self.save_all([*existing, new_item])
        return new_item

    def add(
        self,
        url: str,
        label: str = "",
        key: str = "",
        disabled: bool = False,
    ) -> SimpleAPIItem:
        """Deprecated: use append_endpoint — save() only works for webhooks."""
        return self.append_endpoint(url=url, label=label, key=key, disabled=disabled)

    def _set_endpoints_disabled(
        self,
        disabled: bool,
        indexes: Optional[List[int]] = None,
    ) -> List[SimpleAPIItem]:
        items = self.get()
        target_indexes = indexes if indexes is not None else list(range(len(items)))

        for i in target_indexes:
            if i < 0 or i >= len(items):
                raise ValueError(
                    f"Index out of range: {i} (list length: {len(items)})"
                )
            items[i].disabled = disabled

        self.save_all(items)
        return items

    def enable_endpoints(self, indexes: Optional[List[int]] = None) -> List[SimpleAPIItem]:
        return self._set_endpoints_disabled(False, indexes)

    def disable_endpoints(self, indexes: Optional[List[int]] = None) -> List[SimpleAPIItem]:
        return self._set_endpoints_disabled(True, indexes)
