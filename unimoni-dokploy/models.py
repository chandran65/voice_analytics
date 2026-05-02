import os
from datetime import datetime
from enum import Enum
from functools import lru_cache
from typing import List, Optional

import pytz
from sqlmodel import (
    Field,
    Relationship,
    Session,
    SQLModel,
    create_engine,
)


class Emotion(str, Enum):
    HAPPY = "happy"
    SAD = "sad"
    ANGRY = "angry"
    FRUSTRATED = "frustrated"
    NEUTRAL = "neutral"


class Requirement(str, Enum):
    LOAN = "loan"
    CURRENCY_EXCHANGE = "currency_exchange"
    MISC = "misc"


class Geography(SQLModel):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(nullable=False)


class Country(Geography, table=True):
    __tablename__ = "country"

    zones: List["Zone"] = Relationship(back_populates="country")


class Zone(Geography, table=True):
    __tablename__ = "zone"

    country_id: int = Field(foreign_key="country.id")
    country: Country = Relationship(back_populates="zones")

    regions: List["Region"] = Relationship(back_populates="zone")


class Region(Geography, table=True):
    __tablename__ = "region"

    zone_id: int = Field(foreign_key="zone.id")
    zone: Zone = Relationship(back_populates="regions")

    branches: List["Branch"] = Relationship(back_populates="region")


class Branch(Geography, table=True):
    __tablename__ = "branch"

    region_id: int = Field(foreign_key="region.id")
    region: Region = Relationship(back_populates="branches")

    agents: List["Agent"] = Relationship(back_populates="branch")


class Agent(SQLModel, table=True):
    __tablename__ = "agent"
    id: int | None = Field(default=None, primary_key=True, index=True)
    agent_name: str = Field(nullable=False)

    branch_id: int = Field(foreign_key="branch.id")
    branch: Branch = Relationship(back_populates="agents")
    conversations: List["Conversation"] | None = Relationship(
        back_populates="agent"
    )


class Conversation(SQLModel, table=True):
    __tablename__ = "conversation"
    id: int | None = Field(default=None, primary_key=True, index=True)

    agent_id: int | None = Field(default=None, foreign_key="agent.id")
    agent: Agent | None = Relationship(back_populates="conversations")

    transcript: str = Field(nullable=True)
    call_summary: str = Field(nullable=False)
    transcript_language: str = Field(nullable=False)
    emotion_of_agent: Emotion = Field(nullable=False)
    emotion_of_client: Emotion = Field(nullable=False)
    requirement: Requirement = Field(nullable=False)

    lead_status : str = Field(nullable=True)
    lead_category : str = Field(nullable=True)
    
    date_time: datetime = Field(
        default_factory=lambda: datetime.now(tz=pytz.timezone("Asia/Kolkata"))
    )

    conversation_quality: Optional["ConversationQuality"] = Relationship(
        back_populates="conversation"
    )


class ConversationQuality(SQLModel, table=True):
    __tablename__ = "conversation_quality"
    id: int | None = Field(default=None, primary_key=True, index=True)

    conversation_id: int = Field(foreign_key="conversation.id")
    conversation: Conversation = Relationship(
        back_populates="conversation_quality"
    )

    opening_and_introduction_score: float = Field(nullable=False)
    opening_and_introduction_reason: str = Field(nullable=False)
    opening_and_introduction_max_score: float = Field(nullable=False, default=5)

    active_listening_and_understanding_score: float = Field(nullable=False)
    active_listening_and_understanding_reason: str = Field(nullable=False)
    active_listening_and_understanding_max_score: float = Field(
        nullable=False, default=10
    )

    product_or_process_knowledge_score: float = Field(nullable=False)
    product_or_process_knowledge_reason: str = Field(nullable=False)
    product_or_process_knowledge_max_score: float = Field(
        nullable=False, default=15
    )

    tone_and_attitude_score: float = Field(nullable=False)
    tone_and_attitude_reason: str = Field(nullable=False)
    tone_and_attitude_max_score: float = Field(nullable=False, default=10)

    problem_resolution_score: float = Field(nullable=False)
    problem_resolution_reason: str = Field(nullable=False)
    problem_resolution_max_score: float = Field(nullable=False, default=20)

    object_handling_score: float = Field(nullable=False)
    object_handling_reason: str = Field(nullable=False)
    object_handling_max_score: float = Field(nullable=False, default=10)

    professionalism_and_etiquette_score: float = Field(nullable=False)
    professionalism_and_etiquette_reason: str = Field(nullable=False)
    professionalism_and_etiquette_max_score: float = Field(
        nullable=False, default=10
    )

    cross_selling_score: float = Field(nullable=False)
    cross_selling_reason: str = Field(nullable=False)
    cross_selling_max_score: float = Field(nullable=False, default=10)

    wrap_up_and_next_steps_score: float = Field(nullable=False)
    wrap_up_and_next_steps_reason: str = Field(nullable=False)
    wrap_up_and_next_steps_max_score: float = Field(nullable=False, default=10)

    overall_feedback_reason: str = Field(nullable=False)


class LeadParams(SQLModel, table=True):
    __tablename__ = "lead_params"
    id: int | None = Field(default=None, primary_key=True, index=True)

    conversation_id: int = Field(foreign_key="conversation.id")

    # Call Classification
    nature_of_the_call: str = Field(nullable=False)
    
    # Customer Information
    customer_name: str = Field(nullable=False)
    customer_location: str = Field(nullable=False)
    service_inquired: str = Field(nullable=False)
    amount_requested: str = Field(nullable=False)
    travel_or_usage_date: str = Field(nullable=False)
    
    # Pricing & Charges
    price_quoted_by_agent: str = Field(nullable=False)
    charges_explained: str = Field(nullable=False)
    service_charge_mentioned: str = Field(nullable=False)
    gst_mentioned: str = Field(nullable=False)
    
    # Documentation & Process
    documentation_requirement_explained: str = Field(nullable=False)
    
    # Availability & Alternatives
    currency_availability_status: str = Field(nullable=False)
    alternative_suggested: str = Field(nullable=False)
    alternative_type: str = Field(nullable=False)
    
    # Interaction Quality
    negotiation_handled: str = Field(nullable=False)
    rate_revised_after_negotiation: str = Field(nullable=False)
    customer_confusion_observed_by_agent: str = Field(nullable=False)
    agent_clarification_provided: str = Field(nullable=False)

    # Lead & Follow-up
    contact_details_collected: str = Field(nullable=False)
    whatsapp_followup_offered: str = Field(nullable=False)
    callback_promised: str = Field(nullable=False)
    branch_visit_confirmed: str = Field(nullable=False)
    currency_rate_blocking_requested: str = Field(nullable=False)
    
    # Call Outcome
    customer_intent_at_end_of_call: str = Field(nullable=False)
    transaction_confirmed: str = Field(nullable=False)
    
    # Compliance / Constraints Mentioned
    cash_limit_explained: str = Field(nullable=False)
    payment_mode_explained: str = Field(nullable=False)
    regulatory_restriction_explained: str = Field(nullable=False)


@lru_cache(maxsize=None)
def get_session():
    uri = "sqlite:///database.db"
    engine = create_engine(uri)
    session = Session(engine)
    return session
