import pytest
from gift_advisor.schemas import (
    RecipientProfile,
    GiftCandidate,
    CandidateGiftList,
    CuratedGiftItem,
    EliminatedItem,
    FinalGiftReport,
)

def test_recipient_profile_schema():
    profile = RecipientProfile(
        age_group="20s",
        relationship="Sister",
        occasion="Birthday",
        primary_interests=["Coffee", "Gardening"],
        personality_traits=["Minimalist"],
        anti_preferences=["Clutter", "Electronics"],
        summary="A minimalist coffee lover."
    )
    assert profile.relationship == "Sister"
    assert "Coffee" in profile.primary_interests
    assert "Clutter" in profile.anti_preferences
    assert "physical" in profile.preferred_gift_types


def test_gift_candidate_schema():
    candidate = GiftCandidate(
        title="Artisanal Pour-Over Dripper",
        category="Culinary",
        estimated_price_range="$30 - $40",
        estimated_base_price=35.0,
        fit_rationale="Perfect for daily coffee rituals without clutter."
    )
    assert candidate.estimated_base_price == 35.0
    assert candidate.category == "Culinary"


def test_final_gift_report_schema():
    curated_item = CuratedGiftItem(
        rank=1,
        title="Specialty Coffee Subscription Box",
        category="Consumable / Culinary",
        estimated_price=40.0,
        budget_tier="Sweet Spot",
        why_it_fits="High quality, consumable, leaves no clutter.",
        where_to_buy="Trade Coffee / Local Roaster"
    )
    eliminated_item = EliminatedItem(
        title="High-End Espresso Machine",
        estimated_price=350.0,
        elimination_reason="Exceeds $50 budget limit",
        affordable_alternative="Aeropress & Ceramic Grinder"
    )
    report = FinalGiftReport(
        recipient_summary="29yo sister coffee lover",
        budget_limit=50.0,
        currency="USD",
        curated_recommendations=[curated_item],
        eliminated_ideas=[eliminated_item],
        overall_advice="Package with a handwritten birthday note."
    )

    assert len(report.curated_recommendations) == 1
    assert len(report.eliminated_ideas) == 1
    assert report.budget_limit == 50.0
    assert report.curated_recommendations[0].estimated_price <= report.budget_limit
