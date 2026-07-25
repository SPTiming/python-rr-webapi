"""
WebHooks endpoints for RaceResult Web API
"""

import json
from typing import Any, Dict, List, Optional, Union

from ..types import WebHook


class WebHooks:
    """Contains all API endpoints regarding webhooks"""

    def __init__(self, event_api):
        self.event_api = event_api

    def get(self) -> List[WebHook]:
        response = self.event_api.get("webhooks/get", None)
        data = json.loads(response.decode("utf-8"))
        return [WebHook.from_dict(item) for item in data]

    def save(self, items: List[Union[WebHook, Dict[str, Any]]]) -> List[int]:
        payload = []
        for item in items:
            if isinstance(item, WebHook):
                payload.append(item.to_dict())
            else:
                payload.append(item)
        response = self.event_api.post("webhooks/save", None, payload)
        if not response:
            return []
        return list(json.loads(response.decode("utf-8")))

    def delete(self, webhook_id: int) -> None:
        self.event_api.get("webhooks/delete", {"id": webhook_id})

    def _set_webhooks_disabled(
        self,
        disabled: bool,
        indexes: Optional[List[int]] = None,
    ) -> List[WebHook]:
        items = self.get()
        target_indexes = indexes if indexes is not None else list(range(len(items)))

        for i in target_indexes:
            if i < 0 or i >= len(items):
                raise ValueError(
                    f"Index out of range: {i} (list length: {len(items)})"
                )
            items[i].disabled = disabled

        self.save(items)
        return items

    def enable_webhooks(self, indexes: Optional[List[int]] = None) -> List[WebHook]:
        return self._set_webhooks_disabled(False, indexes)

    def disable_webhooks(self, indexes: Optional[List[int]] = None) -> List[WebHook]:
        return self._set_webhooks_disabled(True, indexes)
