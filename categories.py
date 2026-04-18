"""
Rules-based expense categories.

How it works
------------
* Each rule is (category_name, list of keywords).
* A description is lowercased; we return the **first** category whose **any**
  keyword appears as a substring in that text.
* To add a category: append a new ``("name", ["kw", ...])`` tuple.
  Put more specific or higher-priority categories above generic ones if needed.
* Descriptions that match nothing use ``DEFAULT_CATEGORY``.
"""

from __future__ import annotations

DEFAULT_CATEGORY = "other"

# Order = priority (first match wins). Extend this list to add categories—no need
# to change the matcher function.
CATEGORY_RULES: list[tuple[str, list[str]]] = [
    (
        "food",
        [
            "restaurant",
            "cafe",
            "pizza",
            "burger",
            "coffee",
            "lunch",
            "dinner",
            "breakfast",
            "mcdonalds",
            "kfc",
            "subway",
            "food",
            "eat",
            "kitchen",
            "grocery",
        ],
    ),
    (
        "transport",
        [
            "uber",
            "careem",
            "taxi",
            "bus",
            "train",
            "fuel",
            "petrol",
            "metro",
            "transport",
            "parking",
            "toll",
        ],
    ),
    (
        "bills",
        [
            "electric",
            "electricity",
            "water",
            "internet",
            "phone",
            "bill",
            "utility",
            "rent",
            "gas",
            "subscription",
            "netflix",
            "spotify",
            "ptcl",
        ],
    ),
    (
        "shopping",
        [
            "amazon",
            "store",
            "shop",
            "mall",
            "clothing",
            "shoes",
            "fashion",
            "market",
            "daraz",
            "online",
            "purchase",
        ],
    ),
    (
        "health",
        [
            "pharmacy",
            "doctor",
            "hospital",
            "clinic",
            "medicine",
            "gym",
            "fitness",
            "health",
        ],
    ),
    (
        "education",
        [
            "book",
            "course",
            "university",
            "school",
            "fee",
            "tuition",
            "stationery",
            "library",
        ],
    ),

    (
        "entertainment",
       [
        "cinema", 
        "movie", 
        "concert", 
        "game", 
        "netflix", 
        "spotify",
        "youtube", 
        "ticket", 
        "event", 
        "theatre"
        ],
    )
   
]


def categorise(description: str) -> str:
    """
    Return the first category whose keyword appears in the description,
    otherwise DEFAULT_CATEGORY.
    """
    if description is None:
        return DEFAULT_CATEGORY
    text = str(description).lower().strip()
    if not text or text == "nan":
        return DEFAULT_CATEGORY

    for category, keywords in CATEGORY_RULES:
        for keyword in keywords:
            if keyword in text:
                return category

    return DEFAULT_CATEGORY


def apply_categories(df):
    df["category"] = df["description"].apply(categorise)
    return df
