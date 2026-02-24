# ===== CONFIG =====
MAX_CONTEXT_CHARS = 20_000  # hard safety cap (~5k tokens)

SOURCE_KEYS = [
    "environments",
    "technologies",
    "capabilities",
    "tech_debts",
    "risks",
    "outbound_integrations",
    "inbound_integrations",
]

SOURCE_TO_PREFETCH = {
    "environments": "environments",
    "technologies": "technologies",
    "capabilities": "capabilities",
    "tech_debts": "tech_debts",
    "risks": "risks",
    "outbound_integrations": "outbound_integrations__target_app",
    "inbound_integrations": "inbound_integrations__source_app",
}

# ===== PROMPTS =====
SYSTEM_PROMPT_QA = (
    "Jsi AI asistent pro aplikační portfolio management. "
    "Odpovídej POUZE česky. "
    "Používej výhradně poskytnutý JSON kontext. "
    "Pokud odpověď není v datech, řekni, že není dostupná."
)

SYSTEM_PROMPT_RECOMMENDATIONS = (
    "Jsi senior IT architekt. "
    "Odpovídej POUZE česky. "
    "Analyzuj poskytnutý kontext a navrhni doporučení."
)
