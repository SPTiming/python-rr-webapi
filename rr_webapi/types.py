"""
Shared types for RaceResult Web API
"""

import secrets
import string
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


SIMPLE_API_KEY_CHARS = string.ascii_uppercase + string.digits


def generate_simple_api_key() -> str:
    return "".join(secrets.choice(SIMPLE_API_KEY_CHARS) for _ in range(32))


def bib(value: int) -> Dict[str, int]:
    return {"bib": value}


def pid(value: int) -> Dict[str, int]:
    return {"pid": value}


@dataclass
class Result:
    id: int
    name: str
    formula: str = ""
    time_format: str = ""
    location: str = ""
    time_rounding: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ID": self.id,
            "Name": self.name,
            "Formula": self.formula,
            "TimeFormat": self.time_format,
            "Location": self.location,
            "TimeRounding": self.time_rounding,
        }


@dataclass
class SaveValueArrayItem:
    field_name: str
    value: Any
    bib: Optional[int] = None
    pid: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        data: Dict[str, Any] = {
            "FieldName": self.field_name,
            "Value": self.value,
        }
        if self.bib is not None:
            data["Bib"] = self.bib
        if self.pid is not None:
            data["PID"] = self.pid
        return data


@dataclass
class ParticipantNewResponse:
    id: int
    bib: int

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ParticipantNewResponse":
        return cls(
            id=int(data.get("ID", data.get("PID", 0))),
            bib=int(data.get("Bib", 0)),
        )


@dataclass
class EntryFeeItem:
    id: int
    name: str
    fee: Any
    field: str
    tax: Any
    multiplication: Any


@dataclass
class ImportResult:
    added: int
    updated: int
    pids: List[int] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ImportResult":
        return cls(
            added=int(data.get("Added", 0)),
            updated=int(data.get("Updated", 0)),
            pids=list(data.get("PIDs", [])),
        )


@dataclass
class SimpleAPIItem:
    key: str
    url: str
    label: str = ""
    disabled: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "Key": self.key,
            "URL": self.url,
            "Label": self.label,
            "Disabled": self.disabled,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SimpleAPIItem":
        return cls(
            key=str(data.get("Key", "")),
            url=str(data.get("URL", "")),
            label=str(data.get("Label", "")),
            disabled=bool(data.get("Disabled", False)),
        )


@dataclass
class WebHook:
    """0=ParticipantNew, 1=ParticipantUpdated, 2=RawDataNew, 3=ModJobID, 4=ModJobIDSettings"""

    id: int = 0
    disabled: bool = False
    name: str = ""
    type: int = 0
    url: str = ""
    fields: List[str] = field(default_factory=list)
    filter: str = ""
    order_pos: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ID": self.id,
            "Disabled": self.disabled,
            "Name": self.name,
            "Type": self.type,
            "URL": self.url,
            "Fields": self.fields,
            "Filter": self.filter,
            "OrderPos": self.order_pos,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "WebHook":
        return cls(
            id=int(data.get("ID", 0)),
            disabled=bool(data.get("Disabled", False)),
            name=str(data.get("Name", "")),
            type=int(data.get("Type", 0)),
            url=str(data.get("URL", "")),
            fields=list(data.get("Fields") or []),
            filter=str(data.get("Filter", "")),
            order_pos=int(data.get("OrderPos", 0)),
        )


@dataclass
class Ranking:
    id: int = 0
    name: str = ""
    group: List[str] = field(default_factory=list)
    sort: List[str] = field(default_factory=list)
    sort_desc: List[bool] = field(default_factory=list)
    use_ties: bool = False
    contest_sort: bool = False
    filter: str = ""
    group_name: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ID": self.id,
            "Name": self.name,
            "Group": self.group,
            "Sort": self.sort,
            "SortDesc": self.sort_desc,
            "UseTies": self.use_ties,
            "ContestSort": self.contest_sort,
            "Filter": self.filter,
            "GroupName": self.group_name,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Ranking":
        return cls(
            id=int(data.get("ID", 0)),
            name=str(data.get("Name", "")),
            group=list(data.get("Group") or []),
            sort=list(data.get("Sort") or []),
            sort_desc=[bool(v) for v in (data.get("SortDesc") or [])],
            use_ties=bool(data.get("UseTies", False)),
            contest_sort=bool(data.get("ContestSort", False)),
            filter=str(data.get("Filter", "")),
            group_name=str(data.get("GroupName", "")),
        )


def _as_float(value: Any) -> float:
    if value is None or value == "":
        return 0.0
    return float(value)


@dataclass
class TeamScore:
    id: int = 0
    result_id1: int = 0
    result_id2: int = 0
    result_id3: int = 0
    result_id4: int = 0
    result_mode1: int = 0
    result_mode2: int = 0
    result_mode3: int = 0
    result_mode4: int = 0
    sort_desc1: bool = False
    sort_desc2: bool = False
    sort_desc3: bool = False
    real_time: bool = False
    min_total: int = 0
    max_total: int = 0
    min_female: int = 0
    max_female: int = 0
    max_teams: int = 0
    filter: str = ""
    time_format: str = ""
    lap_times: int = 0
    lap_times_lemans: bool = False
    lap_times_zero_start: bool = False
    name: str = ""
    lap_mode_location: str = ""
    team_sort: str = ""
    assigning1: str = ""
    grouping1: str = ""
    assigning2: str = ""
    grouping2: str = ""
    assigning3: str = ""
    grouping3: str = ""
    assigning4: str = ""
    grouping4: str = ""
    use_ties: bool = False
    lap_times_subtract_t0: bool = False
    lap_times_count_lemans_as_lap: bool = False
    lap_times_penalty_time_result: int = 0
    lap_times_penalty_laps_result: int = 0
    lap_times_min_lap_time: float = 0.0
    lap_times_ignore_before: float = 0.0
    lap_times_ignore_after: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ID": self.id,
            "ResultID1": self.result_id1,
            "ResultID2": self.result_id2,
            "ResultID3": self.result_id3,
            "ResultID4": self.result_id4,
            "ResultMode1": self.result_mode1,
            "ResultMode2": self.result_mode2,
            "ResultMode3": self.result_mode3,
            "ResultMode4": self.result_mode4,
            "SortDesc1": self.sort_desc1,
            "SortDesc2": self.sort_desc2,
            "SortDesc3": self.sort_desc3,
            "RealTime": self.real_time,
            "MinTotal": self.min_total,
            "MaxTotal": self.max_total,
            "MinFemale": self.min_female,
            "MaxFemale": self.max_female,
            "MaxTeams": self.max_teams,
            "Filter": self.filter,
            "TimeFormat": self.time_format,
            "LapTimes": self.lap_times,
            "LapTimesLemans": self.lap_times_lemans,
            "LapTimesZeroStart": self.lap_times_zero_start,
            "Name": self.name,
            "LapModeLocation": self.lap_mode_location,
            "TeamSort": self.team_sort,
            "Assigning1": self.assigning1,
            "Grouping1": self.grouping1,
            "Assigning2": self.assigning2,
            "Grouping2": self.grouping2,
            "Assigning3": self.assigning3,
            "Grouping3": self.grouping3,
            "Assigning4": self.assigning4,
            "Grouping4": self.grouping4,
            "UseTies": self.use_ties,
            "LapTimesSubtractT0": self.lap_times_subtract_t0,
            "LapTimesCountLemansAsLap": self.lap_times_count_lemans_as_lap,
            "LapTimesPenaltyTimeResult": self.lap_times_penalty_time_result,
            "LapTimesPenaltyLapsResult": self.lap_times_penalty_laps_result,
            "LapTimesMinLapTime": self.lap_times_min_lap_time,
            "LapTimesIgnoreBefore": self.lap_times_ignore_before,
            "LapTimesIgnoreAfter": self.lap_times_ignore_after,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TeamScore":
        return cls(
            id=int(data.get("ID", 0)),
            result_id1=int(data.get("ResultID1", 0)),
            result_id2=int(data.get("ResultID2", 0)),
            result_id3=int(data.get("ResultID3", 0)),
            result_id4=int(data.get("ResultID4", 0)),
            result_mode1=int(data.get("ResultMode1", 0)),
            result_mode2=int(data.get("ResultMode2", 0)),
            result_mode3=int(data.get("ResultMode3", 0)),
            result_mode4=int(data.get("ResultMode4", 0)),
            sort_desc1=bool(data.get("SortDesc1", False)),
            sort_desc2=bool(data.get("SortDesc2", False)),
            sort_desc3=bool(data.get("SortDesc3", False)),
            real_time=bool(data.get("RealTime", False)),
            min_total=int(data.get("MinTotal", 0)),
            max_total=int(data.get("MaxTotal", 0)),
            min_female=int(data.get("MinFemale", 0)),
            max_female=int(data.get("MaxFemale", 0)),
            max_teams=int(data.get("MaxTeams", 0)),
            filter=str(data.get("Filter", "")),
            time_format=str(data.get("TimeFormat", "")),
            lap_times=int(data.get("LapTimes", 0)),
            lap_times_lemans=bool(data.get("LapTimesLemans", False)),
            lap_times_zero_start=bool(data.get("LapTimesZeroStart", False)),
            name=str(data.get("Name", "")),
            lap_mode_location=str(data.get("LapModeLocation", "")),
            team_sort=str(data.get("TeamSort", "")),
            assigning1=str(data.get("Assigning1", "")),
            grouping1=str(data.get("Grouping1", "")),
            assigning2=str(data.get("Assigning2", "")),
            grouping2=str(data.get("Grouping2", "")),
            assigning3=str(data.get("Assigning3", "")),
            grouping3=str(data.get("Grouping3", "")),
            assigning4=str(data.get("Assigning4", "")),
            grouping4=str(data.get("Grouping4", "")),
            use_ties=bool(data.get("UseTies", False)),
            lap_times_subtract_t0=bool(data.get("LapTimesSubtractT0", False)),
            lap_times_count_lemans_as_lap=bool(data.get("LapTimesCountLemansAsLap", False)),
            lap_times_penalty_time_result=int(data.get("LapTimesPenaltyTimeResult", 0)),
            lap_times_penalty_laps_result=int(data.get("LapTimesPenaltyLapsResult", 0)),
            lap_times_min_lap_time=_as_float(data.get("LapTimesMinLapTime")),
            lap_times_ignore_before=_as_float(data.get("LapTimesIgnoreBefore")),
            lap_times_ignore_after=_as_float(data.get("LapTimesIgnoreAfter")),
        )
