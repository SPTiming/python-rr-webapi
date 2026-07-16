"""
Event API endpoint modules
"""

from .contests import Contests
from .data import Data
from .participants import Participants
from .rawdata import RawData
from .file import File
from .history import History
from .agegroups import AgeGroups
from .results import Results
from .simpleapi import SimpleAPI

__all__ = ['Contests', 'Data', 'Participants', 'RawData', 'File', 'History', 'AgeGroups', 'Results', 'SimpleAPI'] 