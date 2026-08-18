import pytest
from gift_advisor.runner import GiftAdvisorPipelineRunner, PipelineResult

def test_runner_initialization():
    runner = GiftAdvisorPipelineRunner(model_name="gemini-2.0-flash")
    assert runner.app_name == "gift_advisor_system"
    assert runner.pipeline.name == "gift_advisor_pipeline"
    assert len(runner.pipeline.sub_agents) == 3


def test_pipeline_result_dataclass():
    res = PipelineResult(
        session_id="test_sess",
        recipient_input="Loves books and tea",
        occasion="Holiday",
        relationship="Friend",
        budget_limit=30.0,
        currency="USD",
        recipient_profile="Extracted profile text",
        candidate_gift_ideas="Candidate ideas text",
        final_gift_recommendations="Final report text",
    )
    assert res.session_id == "test_sess"
    assert res.budget_limit == 30.0
    assert "books" in res.recipient_input
    assert res.recipient_profile == "Extracted profile text"
