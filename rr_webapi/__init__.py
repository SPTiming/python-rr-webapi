"""
RaceResult Web API Python Library

A Python implementation of the RaceResult Web API, mirroring the functionality
of the Go library.
"""

from .api import API
from .public import Public
from .eventapi import EventAPI
from .my_raceresult import MyRaceResultApi, flatten_list_rows
from .types import (
    Result,
    SaveValueArrayItem,
    ParticipantNewResponse,
    EntryFeeItem,
    ImportResult,
    SimpleAPIItem,
    WebHook,
    Ranking,
    TeamScore,
    bib,
    pid,
    generate_simple_api_key,
)

__version__ = "1.0.0"
__all__ = [
    "API",
    "Public",
    "EventAPI",
    "MyRaceResultApi",
    "flatten_list_rows",
    "Result",
    "SaveValueArrayItem",
    "ParticipantNewResponse",
    "EntryFeeItem",
    "ImportResult",
    "SimpleAPIItem",
    "WebHook",
    "Ranking",
    "TeamScore",
    "bib",
    "pid",
    "generate_simple_api_key",
] 