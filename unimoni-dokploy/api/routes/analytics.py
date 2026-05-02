from typing import Dict, List, Tuple

from fastapi import APIRouter, status
from sqlmodel import select

from models import (
    Agent,
    Branch,
    Conversation,
    ConversationQuality,
    Country,
    LeadParams,
    Region,
    Zone,
    get_session,
)

router = APIRouter(prefix="/analytics")


@router.get(
    "/full_dump",
    status_code=status.HTTP_200_OK,
)
def get_full_dump():
    session = get_session()
    data = []
    statement = (
        select(
            Conversation,
            ConversationQuality,
            Agent,
        )
        .join(Conversation, Conversation.agent_id == Agent.id)
        .join(ConversationQuality, ConversationQuality.id == Conversation.id)
        .join(Branch, Branch.id == Agent.branch_id)
    )

    for convo, quality, agent in session.exec(statement).all():
        d = {}
        d.update(convo.model_dump())
        d.update(quality.model_dump())
        d.update(agent.model_dump())
        d.update(
            {
                "branch": agent.branch.name,
                "region": agent.branch.region.name,
                "zone": agent.branch.region.zone.name,
                "country": agent.branch.region.zone.country.name,
                "agent_name": agent.agent_name,
            }
        )
        d["total_score"] = (
            quality.opening_and_introduction_score
            + quality.active_listening_and_understanding_score
            + quality.product_or_process_knowledge_score
            + quality.tone_and_attitude_score
            + quality.problem_resolution_score
            + quality.object_handling_score
            + quality.professionalism_and_etiquette_score
            + quality.cross_selling_score
            + quality.wrap_up_and_next_steps_score
        )
        d["max_total_score"] = (
            quality.opening_and_introduction_max_score
            + quality.active_listening_and_understanding_max_score
            + quality.product_or_process_knowledge_max_score
            + quality.tone_and_attitude_max_score
            + quality.problem_resolution_max_score
            + quality.object_handling_max_score
            + quality.professionalism_and_etiquette_max_score
            + quality.cross_selling_max_score
            + quality.wrap_up_and_next_steps_max_score
        )
        data.append(d)
    return data


@router.get(
    "/leads_summary",
    status_code=status.HTTP_200_OK,
)
def get_leads_summary():
    session = get_session()
    data = []
    statement = (
        select(
            Conversation,
            Agent,
            LeadParams,
        )
        .join(Agent, Conversation.agent_id == Agent.id)
        .join(Branch, Branch.id == Agent.branch_id)
        .join(Region, Region.id == Branch.region_id)
        .join(Zone, Zone.id == Region.zone_id)
        .outerjoin(LeadParams, LeadParams.conversation_id == Conversation.id)
    )

    for convo, agent, lead_params in session.exec(statement).all():
        d = {
            "agent_name": agent.agent_name,
            "zone": agent.branch.region.zone.name,
            "branch": agent.branch.name,
            "region": agent.branch.region.name,
            "lead_status": convo.lead_status,
            "lead_category": convo.lead_category,
            "call_summary": convo.call_summary,
                # Call Classification
            "nature_of_the_call" : lead_params.nature_of_the_call,
            
            # Customer Information
            "customer_name" : lead_params.customer_name,
            "customer_location" : lead_params.customer_location,
            "service_inquired" : lead_params.service_inquired,
            "amount_requested" : lead_params.amount_requested,
            "travel_or_usage_date" : lead_params.travel_or_usage_date,
            
            # Pricing & Charges
            "price_quoted_by_agent" : lead_params.price_quoted_by_agent,
            "charges_explained" : lead_params.charges_explained,
            "service_charge_mentioned" : lead_params.service_charge_mentioned,
            "gst_mentioned" : lead_params.gst_mentioned,
            
            # Documentation & Process
            "documentation_requirement_explained" : lead_params.documentation_requirement_explained,
            
            # Availability & Alternatives
            "currency_availability_status" : lead_params.currency_availability_status,
            "alternative_suggested" : lead_params.alternative_suggested,
            "alternative_type" : lead_params.alternative_type,
            
            # Interaction Quality
            "negotiation_handled" : lead_params.negotiation_handled,
            "rate_revised_after_negotiation" : lead_params.rate_revised_after_negotiation,
            "customer_confusion_observed_by_agent" : lead_params.customer_confusion_observed_by_agent,
            "agent_clarification_provided" : lead_params.agent_clarification_provided,

            # Lead & Follow-up 
            "contact_details_collected" : lead_params.contact_details_collected,
            "whatsapp_followup_offered" : lead_params.whatsapp_followup_offered,
            "callback_promised" : lead_params.callback_promised,
            "branch_visit_confirmed" : lead_params.branch_visit_confirmed,
            "currency_rate_blocking_requested" : lead_params.currency_rate_blocking_requested,
                        
            # Call Outcome
            "customer_intent_at_end_of_call" : lead_params.customer_intent_at_end_of_call,
            "transaction_confirmed" : lead_params.transaction_confirmed,
            
            # Compliance / Constraints Mentioned
            "cash_limit_explained" : lead_params.cash_limit_explained,
            "payment_mode_explained" : lead_params.payment_mode_explained,
            "regulatory_restriction_explained" : lead_params.regulatory_restriction_explained,
        }
        data.append(d)
    return data
