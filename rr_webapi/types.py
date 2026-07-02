"""
Shared types for RaceResult Web API
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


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
