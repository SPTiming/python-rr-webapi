"""
Client for my.raceresult.com public portal API.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Union
from urllib.parse import urlencode

import requests


class MyRaceResultError(Exception):
    """Error from my.raceresult.com portal API."""

    def __init__(self, message: str, status: Optional[int] = None, response: Any = None):
        super().__init__(message)
        self.status = status
        self.response = response


def _normalize_tab_config(raw: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    config = raw or {}
    return {
        "InfoText": config.get("InfoText"),
        "Subtype": config.get("Subtype"),
        "StandardDetails": config.get("StandardDetails"),
        "LeaderboardHideCount": config.get("LeaderboardHideCount"),
        "ShowCommentIcon": config.get("ShowCommentIcon"),
        "Lists": config.get("Lists") or [],
    }


def _normalize_page_config(raw: Dict[str, Any]) -> Dict[str, Any]:
    tab = raw.get("Tab") or {}
    tab_config = _normalize_tab_config(raw.get("TabConfig") or tab.get("Config"))

    return {
        "key": str(raw.get("key", "")),
        "server": str(raw.get("server", "")),
        "event_name": str(raw.get("eventname", "")),
        "contests": raw.get("contests") or {},
        "splits": raw.get("splits") or [],
        "event_over": raw.get("EventOver"),
        "time": raw.get("Time"),
        "timer_logo": raw.get("TimerLogo"),
        "timer_url": raw.get("TimerURL"),
        "brand_color_dark": raw.get("BrandColorDark"),
        "list_comments_enabled": raw.get("ListCommentsEnabled"),
        "tab": tab,
        "tab_config": tab_config,
        "contest_colors": raw.get("ContestColors"),
        "raw": raw,
    }


def flatten_list_rows(response: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Flatten nested grouped list data into row dicts keyed by DataFields."""
    fields = response.get("DataFields") or []
    rows: List[Dict[str, Any]] = []

    def walk(node: Any, group_path: List[str]) -> None:
        if isinstance(node, list) and node and isinstance(node[0], list):
            for row in node:
                flat: Dict[str, Any] = {"_group": " > ".join(group_path)}
                for i, field in enumerate(fields):
                    flat[field] = row[i] if i < len(row) else None
                rows.append(flat)
            return

        if isinstance(node, dict):
            for key, value in node.items():
                walk(value, group_path + [key])

    walk(response.get("data") or {}, [])
    return rows


class MyRaceResultApi:
    """Standalone client for my.raceresult.com portal endpoints."""

    def __init__(
        self,
        default_server: str = "my.raceresult.com",
        https: bool = True,
        timeout: float = 30.0,
        user_agent: str = "python-myraceresult/1.0",
    ):
        self.default_server = default_server
        self.https = https
        self.timeout = timeout
        self.user_agent = user_agent

    def _build_url(self, server: str, path: str) -> str:
        protocol = "https" if self.https else "http"
        return f"{protocol}://{server}/{path.lstrip('/')}"

    def _request(self, url: str) -> Any:
        try:
            response = requests.get(
                url,
                headers={"User-Agent": self.user_agent},
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            raise MyRaceResultError(f"Request failed: {exc}") from exc

        if response.status_code != 200:
            raise MyRaceResultError(response.text, response.status_code, response.text)

        return response.json()

    def get_page_config(self, portal_id: str, page: str) -> Dict[str, Any]:
        """Fetch page configuration (tab setup, published lists, key, server shard)."""
        url = self._build_url(self.default_server, f"{portal_id}/{page}/config")
        return _normalize_page_config(self._request(url))

    def get_published_lists(self, portal_id: str, page: str) -> List[Dict[str, Any]]:
        """Return published list entries for a page."""
        config = self.get_page_config(portal_id, page)
        return config["tab_config"]["Lists"]

    def get_list(
        self,
        portal_id: str,
        page: str,
        list_name: str,
        contest: Union[str, int],
        key: Optional[str] = None,
        server: Optional[str] = None,
        leader: Optional[int] = None,
        rank_filter: str = "all",
        term: str = "",
        fav: str = "",
        opened_groups: str = "{}",
    ) -> Dict[str, Any]:
        """Fetch list data as rendered on the portal."""
        if not key or not server:
            config = self.get_page_config(portal_id, page)
            key = key or config["key"]
            server = server or config["server"] or self.default_server

        params = {
            "key": key,
            "listname": list_name,
            "page": page,
            "contest": str(contest),
            "r": rank_filter,
            "l": str(leader if leader is not None else 0),
            "fav": fav,
            "openedGroups": opened_groups,
            "term": term,
        }
        query = urlencode(params)
        url = f"{self._build_url(server, f'{portal_id}/{page}/list')}?{query}"
        return self._request(url)

    def fetch_list(
        self, portal_id: str, page: str, list_selector: str
    ) -> Dict[str, Any]:
        """Fetch config and list data for a published list by ID, ShowAs, or Name."""
        config = self.get_page_config(portal_id, page)
        lists = config["tab_config"]["Lists"]
        selector = list_selector.strip().lower()

        entry = next(
            (
                item
                for item in lists
                if str(item.get("ID", "")).lower() == selector
                or str(item.get("ShowAs", "")).lower() == selector
                or str(item.get("Name", "")).lower() == selector
            ),
            None,
        )

        if entry is None:
            available = ", ".join(
                f"{item.get('ShowAs') or item.get('Name')} ({item.get('ID')})" for item in lists
            )
            raise MyRaceResultError(
                f'List not found: "{list_selector}". Available: {available or "none"}'
            )

        list_data = self.get_list(
            portal_id=portal_id,
            page=page,
            list_name=entry["Name"],
            contest=entry["Contest"],
            key=config["key"],
            server=config["server"],
            leader=entry.get("Leader"),
        )

        return {"config": config, "entry": entry, "list": list_data}

    @staticmethod
    def build_list_query(
        key: str,
        list_name: str,
        page: str,
        contest: Union[str, int],
        leader: int = 0,
        rank_filter: str = "all",
        term: str = "",
        fav: str = "",
        opened_groups: str = "{}",
    ) -> str:
        """Build query string for list endpoint (useful for tests)."""
        params = {
            "key": key,
            "listname": list_name,
            "page": page,
            "contest": str(contest),
            "r": rank_filter,
            "l": str(leader),
            "fav": fav,
            "openedGroups": opened_groups,
            "term": term,
        }
        return urlencode(params)
