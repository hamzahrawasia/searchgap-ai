import pytest

from app.synthesis.digital_serializer import serialize_digital_gap_payload
from app.synthesis.serializer import GapSerializationError


def test_serialize_digital_gap_payload_valid() -> None:
    raw = {
        "keyword": "crm software",
        "target_url": "https://taskflow.example.com",
        "target_name": "TaskFlow",
        "summary": "Gap summary.",
        "serp_position": 3,
        "gaps_identified": ["Missing SSO"],
        "action_plan": [
            {
                "priority": "high",
                "category": "content",
                "title": "Add SSO section",
                "description": "Write enterprise security copy.",
                "rationale": "Competitors mention SSO.",
            }
        ],
    }
    result = serialize_digital_gap_payload(raw)
    assert result.target_name == "TaskFlow"
    assert result.action_plan[0].category == "content_depth"


def test_serialize_digital_gap_payload_requires_actions() -> None:
    with pytest.raises(GapSerializationError, match="action_plan"):
        serialize_digital_gap_payload(
            {
                "keyword": "crm",
                "target_url": "https://example.com",
                "target_name": "Example",
                "summary": "x",
                "action_plan": [],
            }
        )
