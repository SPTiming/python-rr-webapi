"""Contract tests for the reads used by live event sync."""

import json
from datetime import datetime, timezone
from unittest.mock import Mock


class RecordingEventAPI:
    def __init__(self, response):
        self.response = response
        self.calls = []

    def get(self, cmd, params=None):
        self.calls.append(("get", cmd, params))
        if isinstance(self.response, bytes):
            return self.response
        return json.dumps(self.response).encode("utf-8")

    def post(self, cmd, params, data):
        self.calls.append(("post", cmd, params, data))
        return b"{}"


def test_create_blanks_only_uses_createblanks():
    from rr_webapi.endpoints.participants import Participants

    for skip in (False, True):
        api = RecordingEventAPI(b"")
        Participants(api).create_blanks(10, 20, 3, skip)
        assert api.calls == [
            ("get", "part/createblanks", {"from": 10, "to": 20, "contest": 3, "skipExcluded": skip})
        ]
        assert not any(cmd == "part/clearbankinformation" for _, cmd, _ in api.calls)


def test_create_event_copy_mode_preserves_positional_arguments():
    from rr_webapi.eventapi import EventAPI
    from rr_webapi.public import Public

    date = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
    for extra, expected in [((), 0), ((2,), 2)]:
        api = Mock(spec=["get"])
        api.get.return_value = b"123"
        event = Public(api).create_event("Test", date, 756, 8, 7, 4, 3, *extra)
        api.get.assert_called_once_with("", "public/createevent", {
            "name": "Test", "date": date.isoformat(), "country": 756, "copyOf": 8,
            "copymode": expected, "templateID": 7, "mode": 4, "laps": 3,
        })
        assert isinstance(event, EventAPI)
        assert event.get_event_id() == "123"
        assert event.api is api


def test_settings_get_uses_name_or_names():
    from rr_webapi.endpoints.settings import Settings

    event_api = RecordingEventAPI({"EventName": "Janteloppet", "EventDate": "2026-01-01"})
    settings = Settings(event_api)

    assert settings.get() == {}
    assert event_api.calls == []

    settings.get("EventName")
    settings.get("EventName", "EventDate")
    settings.get_value("EventName")
    event_api.response = ["EventName", "EventDate"]
    assert settings.names_by_prefix("Event") == ["EventName", "EventDate"]

    assert event_api.calls[0] == ("get", "settings/getsettings", {"name": "EventName"})
    assert event_api.calls[1] == (
        "get",
        "settings/getsettings",
        {"names": "EventName,EventDate"},
    )
    assert event_api.calls[2][2] == {"name": "EventName"}
    assert event_api.calls[3] == (
        "get",
        "settings/settingnamesbyprefix",
        {"prefix": "Event"},
    )


def test_raw_data_rules_always_send_ids():
    from rr_webapi.endpoints.rawdatarules import RawDataRules

    rule = {
        "ID": 4,
        "ResultID": 9,
        "ContestID": 1,
        "Mode": 1,
        "N": 3,
        "Min": 0,
        "MinOffset": 0,
        "Max": 0,
        "MaxOffset": 0,
        "Ref": 0,
        "RefOffset": 0,
    }
    event_api = RecordingEventAPI([rule])
    rules = RawDataRules(event_api).get(0, 0)

    assert rules == [rule]
    assert event_api.calls == [("get", "rawdatarules/get", {"id": 0, "resultID": 0})]


def test_file_mod_job_ids_split_counters():
    from rr_webapi.endpoints.file import File

    event_api = RecordingEventAPI(b"33194;33192")
    assert File(event_api).mod_job_ids() == (33194, 33192)
    assert event_api.calls == [("get", "file/modjobids", None)]


def test_data_list_keeps_created_modified_filter():
    from rr_webapi.endpoints.data import Data

    event_api = RecordingEventAPI([[322, 1, 1766000000, 1766000100]])
    rows = Data(event_api).list(
        ["ID", "Contest", "Created", "Modified"],
        '(date("unix";[Created])>=1766000000) OR (date("unix";[Modified])>=1766000000)',
    )

    assert rows[0][0] == 322
    _, cmd, params = event_api.calls[0]
    assert cmd == "data/list"
    assert params["fields"] == '["ID", "Contest", "Created", "Modified"]'
    assert "Modified" in params["filter"]
    assert params["listformat"] == "jSON"


def test_webhook_delete_uses_id():
    from rr_webapi.endpoints.webhooks import WebHooks

    event_api = RecordingEventAPI(b"")
    WebHooks(event_api).delete(7)
    assert event_api.calls == [("get", "webhooks/delete", {"id": 7})]


def test_multi_request_posts_the_name_list():
    from rr_webapi.eventapi import EventAPI

    class FakeAPI:
        def __init__(self):
            self.body = None

        def post(self, event_id, cmd, params, data):
            self.body = (event_id, cmd, data)
            return b'{"Contests":[],"Settings":{}}'

    api = FakeAPI()
    result = EventAPI("437710", api).multi_request(
        ["Contests", "Splits", "TimingPoints", "Fields", "Settings"]
    )

    assert api.body == (
        "437710",
        "multirequest",
        ["Contests", "Splits", "TimingPoints", "Fields", "Settings"],
    )
    assert result["Contests"] == []


def test_scoring_reads_use_catalog_endpoints():
    from rr_webapi.endpoints.rankings import Rankings
    from rr_webapi.endpoints.results import Results
    from rr_webapi.endpoints.teamscores import TeamScores

    event_api = RecordingEventAPI([{"ID": 1}])
    Rankings(event_api).get()
    Results(event_api).get()
    TeamScores(event_api).get()

    assert [call[1] for call in event_api.calls] == [
        "ranks/get",
        "results/get",
        "teamscores/get",
    ]
    assert event_api.calls[1][2]["onlyFormulas"] is False
    assert event_api.calls[1][2]["onlyNoFormulas"] is False
