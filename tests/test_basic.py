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
