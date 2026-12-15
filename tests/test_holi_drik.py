"""Holika Dahan and Holi (Rangwali Holi / Dhulandi) vs Drik Panchang, 2024-2030.

Reference: Drik Panchang "Holika Dahan Muhurat" pages per city (geoname-id), read 2026-12-15.
Drik: "The Holi/Dhulandi day when people play with colors is always next day of Holika Dahan".
Tester feedback 2026-12-15 (round 3, entry 14): the app had Holika Dahan 21 Mar 2027 but Holi
23 Mar 2027 in Mumbai.
"""

import pytest

CITIES = {
    "new-delhi": "1261481",
    "mumbai": "1275339",
    "pune": "1259229",
    "toronto": "6167865",
    "vancouver": "6173331",
    "new-york": "5128581",
}

# (city, year): (Holika Dahan, Holi) as published by Drik Panchang.
DRIK = {
    ("new-delhi", 2024): ("2024-03-24", "2024-03-25"),
    ("new-delhi", 2025): ("2025-03-13", "2025-03-14"),
    ("new-delhi", 2026): ("2026-03-03", "2026-03-04"),
    ("new-delhi", 2027): ("2027-03-21", "2027-03-22"),
    ("new-delhi", 2028): ("2028-03-10", "2028-03-11"),
    ("new-delhi", 2029): ("2029-02-28", "2029-03-01"),
    ("new-delhi", 2030): ("2030-03-19", "2030-03-20"),
    ("mumbai", 2024): ("2024-03-24", "2024-03-25"),
    ("mumbai", 2025): ("2025-03-13", "2025-03-14"),
    ("mumbai", 2026): ("2026-03-02", "2026-03-03"),
    ("mumbai", 2027): ("2027-03-21", "2027-03-22"),
    ("mumbai", 2028): ("2028-03-10", "2028-03-11"),
    ("mumbai", 2029): ("2029-02-28", "2029-03-01"),
    ("mumbai", 2030): ("2030-03-19", "2030-03-20"),
    ("pune", 2024): ("2024-03-24", "2024-03-25"),
    ("pune", 2025): ("2025-03-13", "2025-03-14"),
    ("pune", 2026): ("2026-03-02", "2026-03-03"),
    ("pune", 2027): ("2027-03-21", "2027-03-22"),
    ("pune", 2028): ("2028-03-10", "2028-03-11"),
    ("pune", 2029): ("2029-02-28", "2029-03-01"),
    ("pune", 2030): ("2030-03-19", "2030-03-20"),
    ("toronto", 2024): ("2024-03-24", "2024-03-25"),
    ("toronto", 2025): ("2025-03-13", "2025-03-14"),
    ("toronto", 2026): ("2026-03-02", "2026-03-03"),
    ("toronto", 2027): ("2027-03-21", "2027-03-22"),
    ("toronto", 2028): ("2028-03-10", "2028-03-11"),
    ("toronto", 2029): ("2029-02-27", "2029-02-28"),
    ("toronto", 2030): ("2030-03-18", "2030-03-19"),
    ("vancouver", 2024): ("2024-03-24", "2024-03-25"),
    ("vancouver", 2025): ("2025-03-13", "2025-03-14"),
    ("vancouver", 2026): ("2026-03-02", "2026-03-03"),
    ("vancouver", 2027): ("2027-03-21", "2027-03-22"),
    ("vancouver", 2028): ("2028-03-09", "2028-03-10"),
    ("vancouver", 2029): ("2029-02-27", "2029-02-28"),
    ("vancouver", 2030): ("2030-03-18", "2030-03-19"),
    ("new-york", 2024): ("2024-03-24", "2024-03-25"),
    ("new-york", 2025): ("2025-03-13", "2025-03-14"),
    ("new-york", 2026): ("2026-03-02", "2026-03-03"),
    ("new-york", 2027): ("2027-03-21", "2027-03-22"),
    ("new-york", 2028): ("2028-03-10", "2028-03-11"),
    ("new-york", 2029): ("2029-02-27", "2029-02-28"),
    ("new-york", 2030): ("2030-03-18", "2030-03-19"),
}


# Holika Dahan dates where our rule (Purnima in Pradosh, else Purnima at sunrise) differs from
# Drik. Both were already different before Holi followed Holika Dahan; Holi now moves with it.
# - New Delhi 2026: Drik 3 Mar "during Pradosh without Udaya Vyapini Purnima" (Purnima ended
#   5:07 PM, before sunset) while Mumbai, Pune and North America keep 2 Mar. Drik's published
#   rules do not explain the exception (date is past).
# - Vancouver 2028: Purnima touches Pradosh on neither day; Drik keeps the first night (9 Mar,
#   "without Pradosh"), our fallback is the day of Purnima at sunrise (10 Mar).
KNOWN_HOLIKA_DIFFERENCES = {("new-delhi", 2026), ("vancouver", 2028)}


@pytest.mark.parametrize(
    ("city", "year"),
    [
        pytest.param(*key, marks=pytest.mark.xfail(strict=True, reason="Holika Dahan rule"))
        if key in KNOWN_HOLIKA_DIFFERENCES
        else key
        for key in sorted(DRIK)
    ],
)
def test_holika_dahan_and_holi_match_drik(client, city, year):
    response = client.get(
        "/v1/festivals", params={"year": year, "city_id": CITIES[city], "category": "major"}
    )
    assert response.status_code == 200, response.text
    dates = {f["festival_id"]: f["date"] for f in response.json()["festivals"]}
    assert (dates.get("holika-dahan"), dates.get("holi")) == DRIK[(city, year)]


@pytest.mark.parametrize(("city", "year"), sorted(DRIK))
def test_holi_is_the_day_after_holika_dahan(client, city, year):
    from datetime import date

    response = client.get(
        "/v1/festivals", params={"year": year, "city_id": CITIES[city], "category": "major"}
    )
    dates = {f["festival_id"]: f["date"] for f in response.json()["festivals"]}
    gap = date.fromisoformat(dates["holi"]) - date.fromisoformat(dates["holika-dahan"])
    assert gap.days == 1


def test_holi_keeps_its_own_tithi(client):
    response = client.get("/v1/festivals/holi", params={"year": 2027, "city_id": "1275339"})
    holi = response.json()["festivals"][0]
    assert holi["date"] == "2027-03-22"
    assert holi["tithi"]["id"] == "krishna-pratipada"
