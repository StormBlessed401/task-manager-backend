from typing import List, Dict
import re

CATEGORY_KEYWORDS = {
    "scheduling": ["meeting", "schedule", "call", "appointment", "deadline"],
    "finance": ["payment", "invoice", "bill", "budget", "cost", "expense"],
    "technical": ["bug", "fix", "error", "install", "repair", "maintain"],
    "safety": ["safety", "hazard", "inspection", "compliance", "ppe"]
}

PRIORITY_KEYWORDS = {
    "high": ["urgent", "asap", "immediately", "today", "critical", "emergency"],
    "medium": ["soon", "this week", "important"]
}

SUGGESTED_ACTIONS_MAP = {
    "scheduling": [
        "Block calendar",
        "Send invite",
        "Prepare agenda",
        "Set reminder"
    ],
    "finance": [
        "Check budget",
        "Get approval",
        "Generate invoice",
        "Update records"
    ],
    "technical": [
        "Diagnose issue",
        "Check resources",
        "Assign technician",
        "Document fix"
    ],
    "safety": [
        "Conduct inspection",
        "File report",
        "Notify supervisor",
        "Update checklist"
    ],
    "general": []
}


def detect_category(text: str) -> str:
    text = text.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(word in text for word in keywords):
            return category
    return "general"


def detect_priority(text: str) -> str:
    text = text.lower()
    for priority, keywords in PRIORITY_KEYWORDS.items():
        if any(word in text for word in keywords):
            return priority
    return "low"


def extract_entities(text: str) -> Dict:
    entities = {
        "people": re.findall(r"(?:with|by|assign to)\s+([A-Za-z ]+)", text),
        "dates": re.findall(r"\b(today|tomorrow|\d{1,2}/\d{1,2}/\d{2,4})\b", text)
    }
    return entities


def generate_suggested_actions(category: str) -> List[str]:
    return SUGGESTED_ACTIONS_MAP.get(category, [])
