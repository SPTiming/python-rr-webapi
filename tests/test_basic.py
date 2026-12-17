"""
Basic tests for RaceResult Web API Python Library
"""

import pytest
import sys
import os

# Add the parent directory to sys.path to allow importing rr_webapi
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def test_import_main_api():
    """Test that the main API class can be imported"""
    try:
        from rr_webapi import API
        assert API is not None
    except ImportError as e:
        pytest.fail(f"Failed to import API: {e}")

def test_import_endpoints():
    """Test that endpoint modules can be imported"""
    try:
        from rr_webapi.endpoints import data, participants, contests, rawdata, agegroups, results
        assert data is not None
        assert participants is not None
        assert contests is not None
        assert rawdata is not None
        assert agegroups is not None
        assert results is not None
    except ImportError as e:
        pytest.fail(f"Failed to import endpoints: {e}")

def test_import_types():
    """Test that shared types can be imported"""
    from rr_webapi import Result, SaveValueArrayItem, bib, pid

    assert bib(42) == {"bib": 42}
    assert pid(17) == {"pid": 17}
    assert Result(id=10001, name="PRediction").to_dict()["Name"] == "PRediction"
    assert SaveValueArrayItem(field_name="DECIMALTIME10001", value=126, pid=17).to_dict()["PID"] == 17

def test_import_public_api():
    """Test that public API can be imported"""
    try:
        from rr_webapi.public import Public
        assert Public is not None
    except ImportError as e:
        pytest.fail(f"Failed to import Public: {e}")

def test_import_event_api():
    """Test that event API can be imported"""
    try:
        from rr_webapi.eventapi import EventAPI
        assert EventAPI is not None
    except ImportError as e:
        pytest.fail(f"Failed to import EventAPI: {e}")

def test_api_instantiation():
    """Test that API can be instantiated"""
    try:
        from rr_webapi import API
        api = API("test.server.com")
        assert api is not None
        assert hasattr(api, 'public')
        assert hasattr(api, 'event_api')
    except Exception as e:
        pytest.fail(f"Failed to instantiate API: {e}")

def test_event_api_endpoints():
    """Test that EventAPI exposes results and participants helpers"""
    from rr_webapi.eventapi import EventAPI
    from rr_webapi import API

    api = API("test.server.com")
    event_api = api.event_api("12345")
    assert hasattr(event_api, "age_groups")
    assert hasattr(event_api, "results")

    participants = event_api.participants()
    for method_name in [
        "get_fields",
        "get_fields_with_changes",
        "save_expression",
        "save_value_array",
        "save_fields",
        "save",
        "delete",
        "new_participant",
        "entry_fee",
        "create_blanks",
        "swap_bibs",
        "reset_bibs",
        "data_manipulation",
        "clear_bank_information",
        "import_ses",
        "import_participants",
        "free_bib",
        "frequent_clubs",
    ]:
        assert hasattr(participants, method_name), f"Missing Participants.{method_name}"

    results = event_api.results()
    for method_name in ["get", "get_one", "delete", "save"]:
        assert hasattr(results, method_name), f"Missing Results.{method_name}"

    assert hasattr(event_api, "simple_api")
    simple_api = event_api.simple_api()
    for method_name in ["get", "save", "save_all", "delete", "add", "append_endpoint", "enable_endpoints", "disable_endpoints"]:
        assert hasattr(simple_api, method_name), f"Missing SimpleAPI.{method_name}"

    assert hasattr(event_api, "webhooks")
    webhooks = event_api.webhooks()
    for method_name in ["get", "save", "delete", "enable_webhooks", "disable_webhooks"]:
        assert hasattr(webhooks, method_name), f"Missing WebHooks.{method_name}"

    assert hasattr(event_api, "rankings")
    rankings = event_api.rankings()
    for method_name in ["get", "get_one", "delete", "save"]:
        assert hasattr(rankings, method_name), f"Missing Rankings.{method_name}"

    assert hasattr(event_api, "settings")
    settings = event_api.settings()
    for method_name in ["get", "get_value", "names_by_prefix"]:
        assert hasattr(settings, method_name), f"Missing Settings.{method_name}"

    assert hasattr(event_api, "raw_data_rules")
    raw_data_rules = event_api.raw_data_rules()
    assert hasattr(raw_data_rules, "get"), "Missing RawDataRules.get"

    assert hasattr(event_api, "team_scores")
    team_scores = event_api.team_scores()
    for method_name in ["get", "get_one", "delete", "save"]:
        assert hasattr(team_scores, method_name), f"Missing TeamScores.{method_name}"

def test_generate_simple_api_key():
    from rr_webapi import generate_simple_api_key

    key = generate_simple_api_key()
    assert len(key) == 32
    assert key.isalnum()
    assert key == key.upper()

def test_simple_api_append_endpoint_uses_saveall():
    from rr_webapi.endpoints.simpleapi import SimpleAPI

    calls = {"get": 0, "post": []}

    class FakeEventAPI:
        def get(self, cmd, params=None):
            calls["get"] += 1
            return b'[{"Key":"OLD","URL":"data/list","Label":"","Disabled":false}]'

        def post(self, cmd, params, data):
            calls["post"].append((cmd, params, data))
            return b""

    simple_api = SimpleAPI(FakeEventAPI())
    entry = simple_api.append_endpoint(
        url="part/savevaluearray", label="Prediction writer", key="NEWKEY"
    )

    assert calls["get"] == 1
    assert calls["post"][0][0] == "simpleapi/saveall"
    assert calls["post"][0][2][-1]["Key"] == "NEWKEY"
    assert calls["post"][0][2][-1]["URL"] == "part/savevaluearray"
    assert entry.key == "NEWKEY"

def test_simple_api_disable_endpoints_all_uses_saveall():
    from rr_webapi.endpoints.simpleapi import SimpleAPI

    calls = {"get": 0, "post": []}

    class FakeEventAPI:
        def get(self, cmd, params=None):
            calls["get"] += 1
            return b'[{"Key":"A","URL":"data/list","Label":"","Disabled":false},{"Key":"B","URL":"part/getfields","Label":"","Disabled":false}]'

        def post(self, cmd, params, data):
            calls["post"].append((cmd, params, data))
            return b""

    simple_api = SimpleAPI(FakeEventAPI())
    result = simple_api.disable_endpoints()

    assert calls["get"] == 1
    assert calls["post"][0][0] == "simpleapi/saveall"
    assert calls["post"][0][2][0]["Disabled"] is True
    assert calls["post"][0][2][1]["Disabled"] is True
    assert all(item.disabled for item in result)

def test_simple_api_enable_endpoints_by_index_uses_saveall():
    from rr_webapi.endpoints.simpleapi import SimpleAPI

    calls = {"get": 0, "post": []}

    class FakeEventAPI:
        def get(self, cmd, params=None):
            calls["get"] += 1
            return b'[{"Key":"A","URL":"data/list","Label":"","Disabled":true},{"Key":"B","URL":"part/getfields","Label":"","Disabled":true},{"Key":"C","URL":"multirequest","Label":"","Disabled":true}]'

        def post(self, cmd, params, data):
            calls["post"].append((cmd, params, data))
            return b""

    simple_api = SimpleAPI(FakeEventAPI())
    result = simple_api.enable_endpoints([1])

    assert calls["get"] == 1
    assert calls["post"][0][0] == "simpleapi/saveall"
    assert calls["post"][0][2][0]["Disabled"] is True
    assert calls["post"][0][2][1]["Disabled"] is False
    assert calls["post"][0][2][2]["Disabled"] is True
    assert result[1].disabled is False
    assert result[0].disabled is True
    assert result[2].disabled is True

def test_simple_api_enable_endpoints_out_of_range_raises():
    from rr_webapi.endpoints.simpleapi import SimpleAPI

    class FakeEventAPI:
        def get(self, cmd, params=None):
            return b'[{"Key":"A","URL":"data/list","Label":"","Disabled":true}]'

        def post(self, cmd, params, data):
            raise AssertionError("post should not be called")

    simple_api = SimpleAPI(FakeEventAPI())

    try:
        simple_api.enable_endpoints([3])
        assert False, "expected ValueError"
    except ValueError as exc:
        assert "Index out of range: 3 (list length: 1)" in str(exc)

def test_webhooks_save_uses_post():
    from rr_webapi.endpoints.webhooks import WebHooks

    calls = {"get": 0, "post": []}

    class FakeEventAPI:
        def get(self, cmd, params=None):
            calls["get"] += 1
            return b"[]"

        def post(self, cmd, params, data):
            calls["post"].append((cmd, params, data))
            return b"[2,3]"

    webhooks = WebHooks(FakeEventAPI())
    ids = webhooks.save(
        [
            {
                "ID": 2,
                "Disabled": False,
                "Name": "Trackmium part updated",
                "Type": 1,
                "URL": "https://example.com/a",
                "Fields": ["BIB"],
                "Filter": "[CONTEST]=5",
                "OrderPos": 1,
            }
        ]
    )

    assert calls["post"][0][0] == "webhooks/save"
    assert calls["post"][0][2][0]["ID"] == 2
    assert ids == [2, 3]

def test_rankings_get_uses_get():
    from rr_webapi.endpoints.rankings import Rankings

    calls = {"get": []}

    class FakeEventAPI:
        def get(self, cmd, params=None):
            calls["get"].append((cmd, params))
            return b'[{"ID":1,"Name":"OverallRank","Group":["CONTEST","","",""],"Sort":["{LastSplit}.OrderPos","","",""],"SortDesc":[true,false,false,false],"UseTies":true,"ContestSort":false,"Filter":"[STATUS]=0","GroupName":""}]'

        def post(self, cmd, params, data):
            raise AssertionError("post should not be called")

    rankings = Rankings(FakeEventAPI())
    items = rankings.get()

    assert calls["get"][0] == ("ranks/get", None)
    assert len(items) == 1
    assert items[0].id == 1
    assert items[0].name == "OverallRank"

def test_rankings_get_one_uses_get():
    from rr_webapi.endpoints.rankings import Rankings

    calls = {"get": []}

    class FakeEventAPI:
        def get(self, cmd, params=None):
            calls["get"].append((cmd, params))
            return b'{"ID":2,"Name":"GenderRank","Group":["CONTEST","SEX","",""],"Sort":["{LastSplit}.OrderPos","","",""],"SortDesc":[true,false,false,false],"UseTies":true,"ContestSort":false,"Filter":"[STATUS]=0","GroupName":""}'

        def post(self, cmd, params, data):
            raise AssertionError("post should not be called")

    rankings = Rankings(FakeEventAPI())
    item = rankings.get_one(2)

    assert calls["get"][0] == ("ranks/get", {"id": 2})
    assert item.id == 2
    assert item.name == "GenderRank"

def test_rankings_delete_uses_get():
    from rr_webapi.endpoints.rankings import Rankings

    calls = {"get": []}

    class FakeEventAPI:
        def get(self, cmd, params=None):
            calls["get"].append((cmd, params))
            return b""

        def post(self, cmd, params, data):
            raise AssertionError("post should not be called")

    rankings = Rankings(FakeEventAPI())
    rankings.delete(3)

    assert calls["get"][0] == ("ranks/delete", {"id": 3})

def test_rankings_save_uses_post():
    from rr_webapi.endpoints.rankings import Rankings

    calls = {"post": []}

    class FakeEventAPI:
        def get(self, cmd, params=None):
            raise AssertionError("get should not be called")

        def post(self, cmd, params, data):
            calls["post"].append((cmd, params, data))
            return b"[1,2]"

    rankings = Rankings(FakeEventAPI())
    ids = rankings.save(
        [
            {
                "ID": 1,
                "Name": "OverallRank",
                "Group": ["CONTEST", "", "", ""],
                "Sort": ["{LastSplit}.OrderPos", "", "", ""],
                "SortDesc": [True, False, False, False],
                "UseTies": True,
                "ContestSort": False,
                "Filter": "[STATUS]=0",
                "GroupName": "",
            }
        ]
    )

    assert calls["post"][0][0] == "ranks/save"
    assert calls["post"][0][2][0]["ID"] == 1
    assert ids == [1, 2]

def test_teamscores_get_uses_get():
    from rr_webapi.endpoints.teamscores import TeamScores

    calls = {"get": []}

    class FakeEventAPI:
        def get(self, cmd, params=None):
            calls["get"].append((cmd, params))
            return b'[{"ID":1,"Name":"Team Overall","ResultID1":10001,"MinTotal":3,"MaxTotal":5,"Filter":"[CONTEST]=1"}]'

        def post(self, cmd, params, data):
            raise AssertionError("post should not be called")

    team_scores = TeamScores(FakeEventAPI())
    items = team_scores.get()

    assert calls["get"][0] == ("teamscores/get", None)
    assert len(items) == 1
    assert items[0].id == 1
    assert items[0].name == "Team Overall"
    assert items[0].result_id1 == 10001
    assert items[0].min_total == 3

def test_teamscores_get_one_uses_get():
    from rr_webapi.endpoints.teamscores import TeamScores

    calls = {"get": []}

    class FakeEventAPI:
        def get(self, cmd, params=None):
            calls["get"].append((cmd, params))
            return b'[{"ID":2,"Name":"Team Gender","ResultID1":10002}]'

        def post(self, cmd, params, data):
            raise AssertionError("post should not be called")

    team_scores = TeamScores(FakeEventAPI())
    item = team_scores.get_one(2)

    assert calls["get"][0] == ("teamscores/get", {"id": 2})
    assert item.id == 2
    assert item.name == "Team Gender"

def test_teamscores_get_one_not_found():
    from rr_webapi.endpoints.teamscores import TeamScores

    class FakeEventAPI:
        def get(self, cmd, params=None):
            return b"[]"

        def post(self, cmd, params, data):
            raise AssertionError("post should not be called")

    team_scores = TeamScores(FakeEventAPI())
    try:
        team_scores.get_one(99)
        assert False, "expected ValueError"
    except ValueError as exc:
        assert "team score not found" in str(exc)

def test_teamscores_delete_uses_get():
    from rr_webapi.endpoints.teamscores import TeamScores

    calls = {"get": []}

    class FakeEventAPI:
        def get(self, cmd, params=None):
            calls["get"].append((cmd, params))
            return b""

        def post(self, cmd, params, data):
            raise AssertionError("post should not be called")

    team_scores = TeamScores(FakeEventAPI())
    team_scores.delete(3)

    assert calls["get"][0] == ("teamscores/delete", {"id": 3})

def test_teamscores_save_uses_post():
    from rr_webapi.endpoints.teamscores import TeamScores

    calls = {"post": []}

    class FakeEventAPI:
        def get(self, cmd, params=None):
            raise AssertionError("get should not be called")

        def post(self, cmd, params, data):
            calls["post"].append((cmd, params, data))
            return b""

    team_scores = TeamScores(FakeEventAPI())
    team_scores.save(
        {
            "ID": 1,
            "Name": "Team Overall",
            "ResultID1": 10001,
            "MinTotal": 3,
            "MaxTotal": 5,
            "Filter": "[CONTEST]=1",
        }
    )

    assert calls["post"][0][0] == "teamscores/save"
    assert calls["post"][0][1] is None
    assert calls["post"][0][2]["ID"] == 1
    assert calls["post"][0][2]["Name"] == "Team Overall"

def test_webhooks_disable_all_uses_save():
    from rr_webapi.endpoints.webhooks import WebHooks

    calls = {"get": 0, "post": []}

    class FakeEventAPI:
        def get(self, cmd, params=None):
            calls["get"] += 1
            return b'[{"ID":2,"Disabled":false,"Name":"A","Type":1,"URL":"https://a","Fields":["BIB"],"Filter":"","OrderPos":1},{"ID":3,"Disabled":false,"Name":"B","Type":1,"URL":"https://b","Fields":["BIB"],"Filter":"","OrderPos":2}]'

        def post(self, cmd, params, data):
            calls["post"].append((cmd, params, data))
            return b"[2,3]"

    webhooks = WebHooks(FakeEventAPI())
    result = webhooks.disable_webhooks()

    assert calls["get"] == 1
    assert calls["post"][0][0] == "webhooks/save"
    assert calls["post"][0][2][0]["Disabled"] is True
    assert calls["post"][0][2][1]["Disabled"] is True
    assert all(item.disabled for item in result)

def test_webhooks_enable_by_index_uses_save():
    from rr_webapi.endpoints.webhooks import WebHooks

    calls = {"get": 0, "post": []}

    class FakeEventAPI:
        def get(self, cmd, params=None):
            calls["get"] += 1
            return b'[{"ID":2,"Disabled":true,"Name":"A","Type":1,"URL":"https://a","Fields":["BIB"],"Filter":"","OrderPos":1},{"ID":3,"Disabled":true,"Name":"B","Type":1,"URL":"https://b","Fields":["BIB"],"Filter":"","OrderPos":2}]'

        def post(self, cmd, params, data):
            calls["post"].append((cmd, params, data))
            return b"[2,3]"

    webhooks = WebHooks(FakeEventAPI())
    result = webhooks.enable_webhooks([1])

    assert calls["post"][0][0] == "webhooks/save"
    assert calls["post"][0][2][0]["Disabled"] is True
    assert calls["post"][0][2][1]["Disabled"] is False
    assert result[1].disabled is False
    assert result[0].disabled is True

def test_webhooks_enable_out_of_range_raises():
    from rr_webapi.endpoints.webhooks import WebHooks

    class FakeEventAPI:
        def get(self, cmd, params=None):
            return b'[{"ID":2,"Disabled":true,"Name":"A","Type":1,"URL":"https://a","Fields":["BIB"],"Filter":"","OrderPos":1}]'

        def post(self, cmd, params, data):
            raise AssertionError("post should not be called")

    webhooks = WebHooks(FakeEventAPI())

    try:
        webhooks.enable_webhooks([3])
        assert False, "expected ValueError"
    except ValueError as exc:
        assert "Index out of range: 3 (list length: 1)" in str(exc)

def test_results_save_uses_post(monkeypatch):
    from rr_webapi.endpoints.results import Results

    calls = []

    class FakeEventAPI:
        def post(self, cmd, params, data):
            calls.append((cmd, params, data))
            return b""

    results = Results(FakeEventAPI())
    results.save([{"ID": 10001, "Name": "PRediction"}])

    assert calls == [("results/save", None, [{"ID": 10001, "Name": "PRediction"}])]

def test_participants_save_value_array_uses_post(monkeypatch):
    from rr_webapi.endpoints.participants import Participants

    calls = []

    class FakeEventAPI:
        def post(self, cmd, params, data):
            calls.append((cmd, params, data))
            return b""

    participants = Participants(FakeEventAPI())
    participants.save_value_array(
        [{"PID": 17, "FieldName": "DECIMALTIME10001", "Value": 126}],
        no_history=True,
    )

    assert calls == [
        (
            "part/savevaluearray",
            {"noHistory": True},
            [{"PID": 17, "FieldName": "DECIMALTIME10001", "Value": 126}],
        )
    ]

if __name__ == '__main__':
    pytest.main([__file__])
