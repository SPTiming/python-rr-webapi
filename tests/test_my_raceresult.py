"""Tests for my.raceresult.com portal API helpers."""

from rr_webapi.my_raceresult import MyRaceResultApi, flatten_list_rows


FIXTURE = {
    "list": {"ListName": "Test List"},
    "data": {
        "#1_Contest A": {
            "#1_Group X": [
                ["101", "1", "1.", "Alice Runner", "F (1)", "M30", "Split1", "1:00:00", "", "", "", "link", "C(0,0,0)"],
                ["102", "2", "2.", "Bob Runner", "M (1)", "M30", "Split1", "1:05:00", "", "", "", "link", "C(0,0,0)"],
            ],
            "#2_Group Y": [
                ["103", "3", "3.", "Carol Runner", "F (2)", "M40", "Split2", "1:10:00", "", "", "", "link", "C(255,0,255)"]
            ],
        }
    },
    "DataFields": [
        "BIB",
        "ID",
        "WithStatus([RANK11.p])",
        "DisplayName",
        "Gender",
        "AgeGroup",
        "LastSplit",
        "Time",
        "Finish",
        "Gap",
        "Col10",
        "RaceGraphLink",
        "Color",
    ],
    "mid": 123,
    "LiveUpdateInterval": 10,
}


def test_flatten_list_rows():
    rows = flatten_list_rows(FIXTURE)

    assert len(rows) == 3
    assert rows[0]["_group"] == "#1_Contest A > #1_Group X"
    assert rows[0]["BIB"] == "101"
    assert rows[0]["DisplayName"] == "Alice Runner"
    assert rows[0]["RaceGraphLink"] == "link"

    assert rows[2]["_group"] == "#1_Contest A > #2_Group Y"
    assert rows[2]["DisplayName"] == "Carol Runner"
    assert rows[2]["Color"] == "C(255,0,255)"


def test_flatten_list_rows_empty():
    rows = flatten_list_rows({"list": {}, "data": {}, "DataFields": ["BIB"]})
    assert rows == []


def test_build_list_query_encodes_listname():
    query = MyRaceResultApi.build_list_query(
        key="abc123",
        list_name="En ligne|Solo - Overall Live",
        page="live",
        contest=11,
    )

    assert "listname=En+ligne%7CSolo+-+Overall+Live" in query or "listname=En%20ligne%7CSolo%20-%20Overall%20Live" in query
    assert "key=abc123" in query
    assert "page=live" in query
    assert "contest=11" in query
    assert "r=all" in query
    assert "l=0" in query
