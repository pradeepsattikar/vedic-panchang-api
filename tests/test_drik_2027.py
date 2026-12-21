"""Major festival dates and puja times vs Drik Panchang, 2027 check (rules 2026.12.3).

Reference: Drik Panchang festival pages for New Delhi (geoname-id 1261481) and Toronto
(6167865), read 2026-12-20. See notes/verification_2026-12-20_festivals_2027_drik.md
(project repo).
"""

import pytest

from tests.conftest import minutes_apart

NEW_DELHI = {"city_id": "1261481"}
TORONTO = {"city_id": "6167865"}

# Drik "Krishna Janmashtami in Recent Years", New Delhi.
JANMASHTAMI_DELHI = {
    2024: "2024-08-26", 2025: "2025-08-15", 2026: "2026-09-04", 2027: "2027-08-25",
    2028: "2028-08-13", 2029: "2029-09-01", 2030: "2030-08-21", 2031: "2031-08-09",
    2032: "2032-08-28", 2033: "2033-08-17", 2034: "2034-09-05",
}  # fmt: skip

MAHA_NAVAMI_DELHI = {2024: "2024-10-11", 2025: "2025-10-01", 2026: "2026-10-20", 2027: "2027-10-08"}


@pytest.fixture(scope="module")
def festivals(client):
    cache: dict = {}

    def fetch(place: dict, year: int) -> list[dict]:
        key = (tuple(place.items()), year)
        if key not in cache:
            response = client.get("/v1/festivals", params={"year": year, **place})
            assert response.status_code == 200, response.text
            cache[key] = response.json()["festivals"]
        return cache[key]

    return fetch


def _dates(festivals, place, year, festival_id):
    return [f["date"] for f in festivals(place, year) if f["festival_id"] == festival_id]


@pytest.mark.parametrize("year", sorted(JANMASHTAMI_DELHI))
def test_janmashtami_rohini_exception(festivals, year):
    assert _dates(festivals, NEW_DELHI, year, "krishna-janmashtami") == [JANMASHTAMI_DELHI[year]]


def test_janmashtami_toronto_2027(festivals):
    assert _dates(festivals, TORONTO, 2027, "krishna-janmashtami") == ["2027-08-25"]


@pytest.mark.parametrize("year", sorted(MAHA_NAVAMI_DELHI))
def test_maha_navami_madhyahna_second_day(festivals, year):
    assert _dates(festivals, NEW_DELHI, year, "maha-navami") == [MAHA_NAVAMI_DELHI[year]]


def test_sharad_purnima_nishita(festivals):
    assert _dates(festivals, NEW_DELHI, 2027, "sharad-purnima") == ["2027-10-14"]


def _puja(festivals, place, festival_id, day, puja_id):
    occurrence = next(
        f for f in festivals(place, int(day[:4]))
        if f["festival_id"] == festival_id and f["date"] == day
    )  # fmt: skip
    return next(p for p in occurrence["puja_times"] if p["id"] == puja_id)


@pytest.mark.parametrize(
    ("festival_id", "day", "puja_id", "start", "end"),
    [
        ("akshaya-tritiya", "2027-05-09", "purvahna", "05:35", "09:03"),  # cut at Tritiya end
        ("ram-navami", "2027-04-15", "madhyahna", "11:04", "13:38"),  # not cut at Navami end
        ("makar-sankranti", "2027-01-15", "punya_kaal", "07:15", "17:46"),  # night ingress
    ],
)
def test_puja_times_new_delhi_2027(festivals, festival_id, day, puja_id, start, end):
    puja = _puja(festivals, NEW_DELHI, festival_id, day, puja_id)
    assert minutes_apart(puja["start"], f"{day}T{start}") <= 2, puja
    assert minutes_apart(puja["end"], f"{day}T{end}") <= 2, puja


def test_chhath_follows_drik_in_north_america(festivals):
    # Shashthi 10:01 AM 3 Nov - 12:07 PM 4 Nov (Toronto); Drik keeps 4 Nov (founder 2026-12-20).
    assert _dates(festivals, TORONTO, 2027, "chhath-puja") == ["2027-11-04"]
    assert _dates(festivals, NEW_DELHI, 2027, "chhath-puja") == ["2027-11-04"]
