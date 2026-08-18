from google.adk.agents import SequentialAgent
from gift_advisor.config import DEFAULT_MODEL
from gift_advisor.agents.profile_analyzer import create_profile_analyzer_agent
from gift_advisor.agents.idea_finder import create_idea_finder_agent
from gift_advisor.agents.budget_filter import create_budget_filter_agent

def create_gift_advisor_pipeline(model_name: str = DEFAULT_MODEL) -> SequentialAgent:
    """
    Constructs the end-to-end Multi-Agent Gift Recommendation Pipeline using ADK SequentialAgent.

    Pipeline Order:
    1. Profile Analyzer (Extracts recipient persona -> 'recipient_profile')
    2. Idea Finder (Brainstorms candidate ideas -> 'candidate_gift_ideas')
    3. Budget Filter (Filters expensive items & ranks winners -> 'final_gift_recommendations')
    """
    profile_agent = create_profile_analyzer_agent(model_name=model_name)
    idea_agent = create_idea_finder_agent(model_name=model_name)
    budget_agent = create_budget_filter_agent(model_name=model_name)

    pipeline = SequentialAgent(
        name="gift_advisor_pipeline",
        description="Sequential Multi-Agent Gift Recommendation Workflow: Profile Analysis -> Idea Ideation -> Budget Filtering & Curation.",
        sub_agents=[profile_agent, idea_agent, budget_agent]
    )

    return pipeline
