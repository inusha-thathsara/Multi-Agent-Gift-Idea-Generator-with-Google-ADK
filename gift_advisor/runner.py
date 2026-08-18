import uuid
import logging
from typing import Dict, Any, Optional, Callable, AsyncGenerator
from dataclasses import dataclass, field
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.events import Event
from google.genai import types

from gift_advisor.config import DEFAULT_MODEL
from gift_advisor.agents.pipeline import create_gift_advisor_pipeline

logger = logging.getLogger("gift_advisor.runner")

@dataclass
class AgentStepOutput:
    agent_name: str
    content: str
    output_key: Optional[str] = None


@dataclass
class PipelineResult:
    session_id: str
    recipient_input: str
    occasion: str
    relationship: str
    budget_limit: float
    currency: str
    recipient_profile: str = ""
    candidate_gift_ideas: str = ""
    final_gift_recommendations: str = ""
    raw_events: list = field(default_factory=list)
    step_outputs: Dict[str, str] = field(default_factory=dict)


class GiftAdvisorPipelineRunner:
    """
    Orchestration runner for the Multi-Agent Gift Recommendation System.
    Executes the ADK SequentialAgent pipeline and streams execution steps.
    """

    def __init__(self, model_name: str = DEFAULT_MODEL):
        self.model_name = model_name
        self.pipeline = create_gift_advisor_pipeline(model_name=model_name)
        self.session_service = InMemorySessionService()
        self.app_name = "gift_advisor_system"
        self.runner = Runner(
            agent=self.pipeline,
            session_service=self.session_service,
            app_name=self.app_name
        )

    async def run(
        self,
        recipient_input: str,
        occasion: str = "General Occasion",
        relationship: str = "Friend / Loved One",
        budget_limit: float = 50.0,
        currency: str = "USD",
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
        on_step_callback: Optional[Callable[[str, str], None]] = None,
    ) -> PipelineResult:
        """
        Executes the 3-agent pipeline synchronously/asynchronously.

        Args:
            recipient_input: Description of recipient's personality, hobbies, habits
            occasion: e.g. 'Birthday', 'Anniversary', 'Housewarming'
            relationship: e.g. 'Sister', 'Coworker', 'Partner'
            budget_limit: Maximum allowed budget
            currency: Currency symbol or abbreviation (e.g. 'USD', '$', 'EUR')
            user_id: User identifier
            session_id: Unique session ID
            on_step_callback: Optional hook called as each agent completes (agent_name, content)
        """
        user_id = user_id or f"user_{uuid.uuid4().hex[:8]}"
        session_id = session_id or f"session_{uuid.uuid4().hex[:8]}"

        initial_state = {
            "recipient_input": recipient_input,
            "occasion": occasion,
            "relationship": relationship,
            "budget_limit": str(budget_limit),
            "currency": currency,
        }

        # Initialize session state in ADK InMemorySessionService
        await self.session_service.create_session(
            app_name=self.app_name,
            user_id=user_id,
            session_id=session_id,
            state=initial_state,
        )

        result = PipelineResult(
            session_id=session_id,
            recipient_input=recipient_input,
            occasion=occasion,
            relationship=relationship,
            budget_limit=budget_limit,
            currency=currency,
        )

        # Trigger message for the sequential workflow
        trigger_message = types.Content(
            parts=[
                types.Part.from_text(
                    text=f"Please analyze the recipient ({recipient_input}), occasion ({occasion}), "
                         f"relationship ({relationship}) and suggest creative gift ideas strictly within the "
                         f"budget of {budget_limit} {currency}."
                )
            ]
        )

        async for event in self.runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=trigger_message,
        ):
            result.raw_events.append(event)
            
            # Inspect event details to capture step outputs
            if hasattr(event, "message") and event.message:
                for part in getattr(event.message, "parts", []):
                    if hasattr(part, "text") and part.text:
                        node_name = getattr(event, "node_name", None) or getattr(event, "author", "agent")
                        if node_name:
                            result.step_outputs[node_name] = result.step_outputs.get(node_name, "") + part.text
                            if on_step_callback:
                                on_step_callback(node_name, part.text)

        # Retrieve final saved session state from ADK
        final_session = await self.session_service.get_session(
            app_name=self.app_name,
            user_id=user_id,
            session_id=session_id,
        )

        if final_session and final_session.state:
            result.recipient_profile = final_session.state.get("recipient_profile", "")
            result.candidate_gift_ideas = final_session.state.get("candidate_gift_ideas", "")
            result.final_gift_recommendations = final_session.state.get("final_gift_recommendations", "")

        # Fallback to collected step outputs if state keys were placed directly in messages
        if not result.recipient_profile and "profile_analyzer" in result.step_outputs:
            result.recipient_profile = result.step_outputs["profile_analyzer"]
        if not result.candidate_gift_ideas and "idea_finder" in result.step_outputs:
            result.candidate_gift_ideas = result.step_outputs["idea_finder"]
        if not result.final_gift_recommendations and "budget_filter" in result.step_outputs:
            result.final_gift_recommendations = result.step_outputs["budget_filter"]

        return result
