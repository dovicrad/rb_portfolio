from .constants import SOURCE_KEYS

# ===== SCHEMAS =====
SCHEMA_SOURCE_SELECTION = {
    "name": "source_selection",
    "schema": {
        "type": "object",
        "properties": {
            "sources": {
                "type": "array",
                "items": {"type": "string", "enum": SOURCE_KEYS},
            }
        },
        "required": ["sources"],
        "additionalProperties": False,
    },
}

SCHEMA_RECOMMENDATIONS = {
    "name": "portfolio_recommendations",
    "schema": {
        "type": "object",
        "properties": {
            "top_refactoring_apps": {
                "type": "array",
                "maxItems": 5,
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "reason": {"type": "string"},
                    },
                    "required": ["name", "reason"],
                },
            },
            "main_risks": {"type": "string"},
            "tech_debt_areas": {"type": "string"},
        },
        "required": [
            "top_refactoring_apps",
            "main_risks",
            "tech_debt_areas",
        ],
        "additionalProperties": False,
    },
}
