"""
Age Groups API endpoints for RaceResult Web API
"""

import json
from datetime import datetime
from typing import Dict, Any, List, Union


class AgeGroups:
    """Contains all API endpoints regarding age groups"""

    def __init__(self, event_api):
        self.event_api = event_api

    def pdf(self) -> bytes:
        """Returns a PDF with all age groups"""
        return self.event_api.get("agegroups/pdf", None)

    def get(self, contest: int, set: int, name: str = "") -> List[Dict[str, Any]]:
        """
        Get age groups matching the given filters

        Args:
            contest: Contest ID
            set: Age group set ID
            name: Filter by name (optional)

        Returns:
            List of age group dictionaries
        """
        params = {"contest": contest, "set": set, "name": name}
        response = self.event_api.get("agegroups/get", params)
        return json.loads(response.decode("utf-8"))

    def delete(self, id: int, contest: int, set: int) -> None:
        """
        Delete age groups

        Args:
            id: Age group ID
            contest: Contest ID
            set: Age group set ID
        """
        params = {"id": id, "contest": contest, "set": set}
        self.event_api.get("agegroups/delete", params)

    def save(self, items: List[Dict[str, Any]]) -> List[int]:
        """
        Save age groups and return the age group IDs

        Args:
            items: List of age group dictionaries

        Returns:
            List of saved age group IDs
        """
        response = self.event_api.post("agegroups/save", None, items)
        return json.loads(response.decode("utf-8"))

    def generate(
        self,
        mode: str,
        contest: int,
        set: int,
        age_base: bool,
        date: Union[str, datetime],
        lang: str,
    ) -> List[Dict[str, Any]]:
        """
        Generate new age groups from templates

        Args:
            mode: Generation mode
            contest: Contest ID
            set: Age group set ID
            age_base: Whether to use age base date
            date: Reference date (string or datetime)
            lang: Language code

        Returns:
            List of generated age group dictionaries
        """
        date_param = date.isoformat() if isinstance(date, datetime) else date
        params = {
            "mode": mode,
            "contest": contest,
            "set": set,
            "ageBase": age_base,
            "date": date_param,
            "lang": lang,
        }
        response = self.event_api.get("agegroups/generate", params)
        return json.loads(response.decode("utf-8"))

    def reassign(
        self,
        contest: int,
        identifier: Dict[str, int],
        set: int,
        add_only: bool,
    ) -> None:
        """
        Reassign age groups

        Args:
            contest: Contest ID
            identifier: Participant identifier (e.g. {"Bib": 123} or {"PID": 456})
            set: Age group set ID
            add_only: Only add assignments, do not replace existing
        """
        params: Dict[str, Any] = {
            "contest": contest,
            "set": set,
            "addOnly": add_only,
        }
        for key, value in identifier.items():
            params[key.lower()] = value
        self.event_api.get("agegroups/reassign", params)
