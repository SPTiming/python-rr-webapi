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
