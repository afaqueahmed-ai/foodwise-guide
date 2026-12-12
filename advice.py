"""General food-safety guidance per category (not from the USDA dataset)."""

DEFAULT = {
    "signs": [
        "Sour, off or unusual smell",
        "Slimy, sticky or sweating surface",
        "Mould, discolouration or a bulging pack",
    ],
    "tip": "When in doubt, throw it out. Smell and looks alone cannot prove food is safe.",
}

BY_KEYWORD = {
    "Meat": {
        "signs": ["Sour or ammonia-like smell", "Slimy or sticky film", "Grey, green or brown patches"],
        "tip": "Keep raw meat on the lowest fridge shelf and cook it to a safe core temperature.",
    },
    "Poultry": {
        "signs": ["Strong sour smell", "Slimy texture", "Grey or greenish colour"],
        "tip": "Never wash raw poultry. Cook it through until no pink remains and juices run clear.",
    },
    "Seafood": {
        "signs": ["Strong fishy or ammonia smell", "Dull, sunken eyes or slimy skin", "Mushy flesh"],
        "tip": "Fish spoils fast. Keep it very cold and use it within a day or two.",
    },
    "Dairy": {
        "signs": ["Sour smell or taste", "Curdling or lumps", "Mould (other than on hard cheese rind)"],
        "tip": "Keep dairy in the main fridge body, not the door, where it is warmer.",
    },
    "Produce - Fresh Fruits": {
        "signs": ["Mould or fermented smell", "Very soft or leaking spots", "Wrinkled, collapsed skin"],
        "tip": "Wash just before eating. Store ethylene producers (apples, bananas) away from other produce.",
    },
    "Produce - Fresh Vegetables": {
        "signs": ["Slimy leaves", "Mould or black patches", "Sour smell"],
        "tip": "Keep leafy greens dry and cool, and wash right before use.",
    },
    "Baked": {
        "signs": ["Visible mould", "Stale, hard or off smell"],
        "tip": "Mould spreads through soft bread, so discard the whole loaf, not just the spot.",
    },
    "Beverages": {
        "signs": ["Cloudy or fizzy when it should not be", "Sour smell", "Swollen pack"],
        "tip": "Once opened, keep juice and milk drinks cold and finish them within the listed time.",
    },
    "Baby Food": {
        "signs": ["Any off smell", "Separated or discoloured contents", "Dented or bulging container"],
        "tip": "For babies, be extra strict: discard leftovers from a used spoon or bottle.",
    },
    "Condiments": {
        "signs": ["Mould around the rim", "Separation with an off smell", "Bulging lid"],
        "tip": "Use a clean spoon each time and keep the cap tight.",
    },
    "Canned": {
        "signs": ["Bulging, leaking or badly dented can", "Spurting liquid when opened", "Foul smell"],
        "tip": "Never taste food from a bulging can. Discard it without opening.",
    },
}


def advice_for(category: str) -> dict:
    for key, val in BY_KEYWORD.items():
        if key.lower() in category.lower():
            return val
    return DEFAULT
