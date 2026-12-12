from datetime import date

import foodkb
from advice import advice_for


def test_load_and_search():
    foods, cats = foodkb.load_foods()
    assert len(foods) > 400 and len(cats) == 25
    hits = foodkb.search(foods, "butter")
    assert hits and "butter" in hits[0].name.lower()


def test_format_span():
    assert foodkb.format_span(3, 5, "Days") == ("3-5 days", 5.0)
    assert foodkb.format_span(1, 1, "Weeks")[0] == "1 week"
    assert foodkb.format_span(None, None, "Not Recommended") == ("Not recommended", None)
    assert foodkb.format_span(2, 2, "Year")[0] == "2 years" or foodkb.format_span(2, 2, "Year")[0].startswith("2")


def test_butter_entries():
    foods, _ = foodkb.load_foods()
    butter = foodkb.search(foods, "butter")[0]
    assert butter.by_place("fridge") and butter.by_place("freezer")


def test_use_by_and_days_left():
    d = foodkb.use_by_date(date(2026, 1, 1), 5)
    assert d == date(2026, 1, 6)
    assert foodkb.days_left(d, today=date(2026, 1, 4)) == 2
    assert foodkb.use_by_date(date(2026, 1, 1), None) is None


def test_category_filter_and_advice():
    foods, _ = foodkb.load_foods()
    cat = foods[0].category
    assert all(f.category == cat for f in foodkb.search(foods, "", cat))
    assert advice_for("Seafood - Fresh")["signs"]
    assert advice_for("Nothing")["tip"]
