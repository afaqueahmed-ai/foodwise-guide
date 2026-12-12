"""Knowledge base helpers for the FoodWise Guide.

Storage durations come from the USDA FSIS FoodKeeper dataset (public domain).
Everything else (spoilage signs, safety notes) is general food-safety guidance.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

DATA_FILE = Path(__file__).with_name("foodkeeper.json")

_UNIT_DAYS = {"hours": 0.0417, "days": 1, "weeks": 7, "months": 30, "year": 365, "years": 365}
_SPECIAL = {
    "not recommended": "Not recommended",
    "indefinitely": "Indefinitely",
    "when ripe": "Until ripe",
    "package use-by date": "Until the pack's use-by date",
}


@dataclass
class Entry:
    place: str          # pantry | fridge | freezer
    when: str           # human label for the situation
    text: str           # e.g. "3-5 days"
    days_max: float | None  # upper bound in days (None if not numeric)
    tip: str = ""


@dataclass
class Food:
    id: int
    name: str
    category: str
    keywords: str
    entries: list[Entry] = field(default_factory=list)

    def by_place(self, place: str) -> list[Entry]:
        return [e for e in self.entries if e.place == place]


def format_span(lo, hi, metric) -> tuple[str, float | None]:
    """Turn (min, max, metric) into ("3-5 days", 5.0)."""
    if not metric:
        return "", None
    key = str(metric).strip().lower()
    if key in _SPECIAL:
        return _SPECIAL[key], None
    unit = key if key in _UNIT_DAYS else None
    if unit is None or hi is None and lo is None:
        return "", None
    lo = lo if lo is not None else hi
    hi = hi if hi is not None else lo
    shown_unit = metric.lower()
    if hi == 1 and shown_unit.endswith("s"):
        shown_unit = shown_unit[:-1]
    if shown_unit == "year" and hi != 1:
        shown_unit = "years"
    span = f"{_num(lo)}" if lo == hi else f"{_num(lo)}-{_num(hi)}"
    return f"{span} {shown_unit}", float(hi) * _UNIT_DAYS[unit]


def _num(v) -> str:
    return str(int(v)) if float(v).is_integer() else str(v)


# (prefix in the dataset, place, label)
_FIELDS = [
    ("DOP_Pantry", "pantry", "From purchase date"),
    ("Pantry", "pantry", "After the printed date"),
    ("Pantry_After_Opening", "pantry", "After opening"),
    ("DOP_Refrigerate", "fridge", "From purchase date"),
    ("Refrigerate", "fridge", "After the printed date"),
    ("Refrigerate_After_Opening", "fridge", "After opening"),
    ("Refrigerate_After_Thawing", "fridge", "After thawing"),
    ("DOP_Freeze", "freezer", "From purchase date"),
    ("Freeze", "freezer", "After the printed date"),
]


def _tip(raw: dict, prefix: str) -> str:
    for key in (f"{prefix}_tips", f"{prefix}_Tips"):
        if raw.get(key):
            return str(raw[key]).strip()
    return ""


def parse_food(raw: dict, categories: dict) -> Food:
    name = raw["Name"].strip()
    if raw.get("Name_subtitle"):
        name = f"{name} ({str(raw['Name_subtitle']).strip()})"
    food = Food(
        id=int(raw["ID"]),
        name=name,
        category=categories.get(str(raw["Category_ID"]), "Other"),
        keywords=str(raw.get("Keywords", "")),
    )
    for prefix, place, label in _FIELDS:
        text, days = format_span(
            raw.get(f"{prefix}_Min"), raw.get(f"{prefix}_Max"), raw.get(f"{prefix}_Metric")
        )
        if text:
            food.entries.append(Entry(place, label, text, days, _tip(raw, prefix)))
    return food


def load_foods(path: Path = DATA_FILE) -> tuple[list[Food], dict]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    cats = data["categories"]
    foods = [parse_food(p, cats) for p in data["products"]]
    foods = [f for f in foods if f.entries]
    foods.sort(key=lambda f: f.name.lower())
    return foods, cats


def search(foods: list[Food], query: str, category: str | None = None) -> list[Food]:
    """Case-insensitive search over names and keywords; name matches rank first."""
    q = query.strip().lower()
    pool = [f for f in foods if not category or f.category == category]
    if not q:
        return pool
    words = q.split()
    scored = []
    for f in pool:
        hay = f"{f.name} {f.keywords}".lower()
        if all(w in hay for w in words):
            rank = 0 if f.name.lower().startswith(q) else 1 if q in f.name.lower() else 2
            scored.append((rank, len(f.name), f.name.lower(), f))
    scored.sort(key=lambda t: t[:3])
    return [t[3] for t in scored]


def use_by_date(bought: date, days: float | None) -> date | None:
    if days is None:
        return None
    return bought + timedelta(days=round(days))


def days_left(target: date, today: date | None = None) -> int:
    return (target - (today or date.today())).days
