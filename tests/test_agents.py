import pytest
from google.adk.agents import LlmAgent, SequentialAgent
from gift_advisor.agents.profile_analyzer import create_profile_analyzer_agent
from gift_advisor.agents.idea_finder import create_idea_finder_agent
from gift_advisor.agents.budget_filter import create_budget_filter_agent
from gift_advisor.agents.pipeline import create_gift_advisor_pipeline

def test_profile_analyzer_agent_init():
    agent = create_profile_analyzer_agent(model_name="gemini-2.0-flash")
    assert isinstance(agent, LlmAgent)
    assert agent.name == "profile_analyzer"
    assert agent.output_key == "recipient_profile"
    assert "recipient_input" in agent.instruction


def test_idea_finder_agent_init():
    agent = create_idea_finder_agent(model_name="gemini-2.0-flash")
    assert isinstance(agent, LlmAgent)
    assert agent.name == "idea_finder"
    assert agent.output_key == "candidate_gift_ideas"
    assert "{recipient_profile}" in agent.instruction


def test_budget_filter_agent_init():
    agent = create_budget_filter_agent(model_name="gemini-2.0-flash")
    assert isinstance(agent, LlmAgent)
    assert agent.name == "budget_filter"
    assert agent.output_key == "final_gift_recommendations"
    assert "{budget_limit}" in agent.instruction
    assert "{candidate_gift_ideas}" in agent.instruction


def test_pipeline_assembly():
    pipeline = create_gift_advisor_pipeline(model_name="gemini-2.0-flash")
    assert isinstance(pipeline, SequentialAgent)
    assert pipeline.name == "gift_advisor_pipeline"
    assert len(pipeline.sub_agents) == 3
    sub_agent_names = [a.name for a in pipeline.sub_agents]
    assert sub_agent_names == ["profile_analyzer", "idea_finder", "budget_filter"]
