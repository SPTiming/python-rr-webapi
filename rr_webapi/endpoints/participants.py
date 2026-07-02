"""
Participants API endpoints for RaceResult Web API
"""

import json
from typing import Any, Dict, List, Union

from ..types import ImportResult, ParticipantNewResponse, SaveValueArrayItem


def _identifier_params(identifier: Dict[str, int]) -> Dict[str, int]:
    return {key.lower(): value for key, value in identifier.items()}


def _int_slice_to_string(values: List[int]) -> str:
    return ",".join(str(value) for value in values)


class Participants:
    """Contains all API endpoints regarding participants"""

    def __init__(self, event_api):
        self.event_api = event_api

    def get_fields(self, identifier: Dict[str, int], fields: List[str]) -> Dict[str, Any]:
        params = _identifier_params(identifier)
        if fields:
            params["fields"] = json.dumps(fields)
        response = self.event_api.get("part/getfields", params)
        return json.loads(response.decode("utf-8"))

    def get_fields_with_changes(
        self,
        identifier: Dict[str, int],
        fields: List[str],
        changes: Dict[str, Any],
    ) -> Dict[str, Any]:
        params = _identifier_params(identifier)
        if fields:
            params["fields"] = json.dumps(fields)
        response = self.event_api.post("part/getfieldswithchanges", params, changes)
        return json.loads(response.decode("utf-8"))

    def save_expression(
        self,
        identifier: Dict[str, int],
        field: str,
        expression: str,
        no_history: bool = False,
    ) -> None:
        params = {
            **_identifier_params(identifier),
            "field": field,
            "expression": expression,
            "noHistory": no_history,
        }
        self.event_api.get("part/saveexpression", params)

    def save_value_array(
        self,
        values: List[Union[SaveValueArrayItem, Dict[str, Any]]],
        no_history: bool = False,
    ) -> None:
        payload = []
        for item in values:
            if isinstance(item, SaveValueArrayItem):
                payload.append(item.to_dict())
            else:
                payload.append(item)
        self.event_api.post("part/savevaluearray", {"noHistory": no_history}, payload)

    def save_fields(
        self,
        identifier: Dict[str, int],
        values: Dict[str, Any],
        no_history: bool = False,
    ) -> None:
        params = {
            **_identifier_params(identifier),
            "noHistory": no_history,
        }
        self.event_api.post("part/savefields", params, values)

    def save(self, participants: List[Dict[str, Any]], no_history: bool = False) -> None:
        self.event_api.post("part/savefields", {"noHistory": no_history}, participants)

    def delete(self, filter_str: str, identifier: Dict[str, int], contest: int = 0) -> None:
        params = {
            "filter": filter_str,
            **_identifier_params(identifier),
            "contest": contest,
        }
        self.event_api.get("part/delete", params)

    def new_participant(
        self,
        bib: int,
        contest: int,
        first_free: bool = False,
    ) -> ParticipantNewResponse:
        params = {
            "bib": bib,
            "contest": contest,
            "firstfree": first_free,
            "v2": True,
        }
        response = self.event_api.get("part/new", params)
        return ParticipantNewResponse.from_dict(json.loads(response.decode("utf-8")))

    def entry_fee(self, bibs: List[int]) -> List[Dict[str, Any]]:
        response = self.event_api.get("part/entryfee", {"bibs": _int_slice_to_string(bibs)})
        return json.loads(response.decode("utf-8"))

    def create_blanks(
        self,
        from_bib: int,
        to_bib: int,
        contest: int,
        skip_excluded: bool = False,
    ) -> None:
        params = {
            "from": from_bib,
            "to": to_bib,
            "contest": contest,
            "skipExcluded": skip_excluded,
        }
        self.event_api.get("part/clearbankinformation", params)

    def swap_bibs(self, bib1: int, bib2: int) -> None:
        self.event_api.get("part/swapbibs", {"bib1": bib1, "bib2": bib2})

    def reset_bibs(
        self,
        sort: str,
        first_bib: int,
        ranges: bool,
        filter_str: str,
        no_history: bool = False,
    ) -> None:
        params = {
            "sort": sort,
            "firstBib": first_bib,
            "ranges": ranges,
            "filter": filter_str,
            "noHistory": no_history,
        }
        self.event_api.get("part/resetbibs", params)

    def data_manipulation(
        self,
        values: Dict[str, str],
        filter_str: str,
        no_history: bool = False,
    ) -> None:
        params = {"filter": filter_str, "noHistory": no_history}
        self.event_api.post("part/datamanipulation", params, values)

    def clear_bank_information(
        self,
        identifier: Dict[str, int],
        contest: int,
        filter_str: str,
    ) -> None:
        params = {
            **_identifier_params(identifier),
            "contest": contest,
            "filter": filter_str,
        }
        self.event_api.get("part/clearbankinformation", params)

    def import_ses(
        self,
        file: bytes,
        filter_str: str = "",
        identity: str = "",
        add_participants: bool = False,
        update_participants: bool = False,
        contest_from: int = 0,
        contest_to: int = 0,
        times_from: int = 0,
        times_to: int = 0,
        import_raw_data: bool = False,
    ) -> ImportResult:
        params = {
            "filter": filter_str,
            "identity": identity,
            "addParticipants": add_participants,
            "updateParticipants": update_participants,
            "contestFrom": contest_from,
            "contestTo": contest_to,
            "timesFrom": times_from,
            "timesTo": times_to,
            "importRawData": import_raw_data,
        }
        response = self.event_api.post("part/importses", params, file)
        return ImportResult.from_dict(json.loads(response.decode("utf-8")))

    def import_participants(
        self,
        file: bytes,
        add_participants: bool = False,
        update_participants: bool = False,
        col_handling: int = 0,
        identity_columns: int = 0,
        lang: str = "",
    ) -> ImportResult:
        params = {
            "addParticipants": add_participants,
            "updateParticipants": update_participants,
            "colHandling": col_handling,
            "identityColumns": identity_columns,
            "lang": lang,
        }
        response = self.event_api.post("part/import", params, file)
        return ImportResult.from_dict(json.loads(response.decode("utf-8")))

    def free_bib(self, max_bib_plus1: bool, contest: int, preferred: int = 0) -> int:
        params = {
            "maxBibPlus1": max_bib_plus1,
            "contest": contest,
            "preferred": preferred,
        }
        response = self.event_api.get("part/freebib", params)
        return int(response.decode("utf-8"))

    def frequent_clubs(self, wildcard: str, max_number: int) -> List[str]:
        response = self.event_api.get(
            "part/frequentclubs",
            {"wildcard": wildcard, "maxNumber": max_number},
        )
        return json.loads(response.decode("utf-8"))
