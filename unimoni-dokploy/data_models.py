from typing import Literal

from pydantic import BaseModel, Field


class CallAnalysis(BaseModel):
    transcript_in_speaker_language: str = Field(
        description=(
            "The full transcript of the call between the agent and the client in the speakers language only. "
            "Include speaker labels for 'Agent' and 'Client'."
        )
    )
    call_summary: str = Field(
        description="The complete summary of the transcript of the call."
    )
    transcript_language: str = Field(
        description="The language spoken in the call transcript."
    )
    emotion_of_agent: Literal["happy", "sad", "angry", "frustrated", "neutral"]
    emotion_of_client: Literal["happy", "sad", "angry", "frustrated", "neutral"]
    requirement: Literal["loan", "currency_exchange", "misc"] = Field(
        description="The main requirement of the customer from the call, classified as 'loan', 'currency_exchange', or 'misc'."
    )
    lead_status: Literal["no_lead", "warm_lead", "hot_lead", "follow_up_lead"] = Field(
        description="Status of the lead generated from the call."
    )
    lead_category: Literal["foreign_exchange","travel_and_holidays","loan","money_transfer","insurance","unimoni_wallet" , "misc","null"] = Field(
        description="Category of the lead generated from the call. (null if no lead is generated)."
    )

class LeadParamsTest(BaseModel):
    nature_of_the_call : Literal["inquiry", "follow_up", "negotiation", "complaint"] = Field(
        description="Nature of the call classified as 'inquiry', 'follow_up', 'negotiation', or 'complaint'."
    )

    customer_name : str = Field(
        description="The name of the customer involved in the call. 'NA' if not mentioned."
    )
    customer_location: str = Field(
        description="The location of the customer involved in the call. 'NA' if not mentioned."
    )
    service_inquired: str = Field(
        description="The service inquired by the customer during the call. 'NA' if not mentioned."
    )
    amount_requested: str = Field(
        description="The amount requested by the customer during the call. 'NA' if not mentioned."
    )
    travel_or_usage_date: str = Field(
        description="The travel or usage date mentioned by the customer during the call. 'NA' if not mentioned."
    )
    
    price_quoted_by_agent : str = Field(
        description="The price quoted by the agent during the call. 'NA' if not mentioned."
    )
    charges_explained : Literal["yes", "no"]  = Field(
        description="Whether the agent explained the charges to the customer during the call."
    )
    service_charge_mentioned : Literal["yes", "no"]  = Field(
        description="Whether the service charge mentioned by the agent during the call."
    )
    gst_mentioned : Literal["yes", "no"]  = Field(
        description="Whether the GST charges mentioned by the agent during the call."
    )
    documentation_requirement_explained  : Literal["yes", "no"]  = Field(
        description="Whether the documentation requirement was explained by the agent during the call."
    )
    currency_availability_status  : Literal["available ", "not_available", "partial", "NA"]  = Field(
        description="The Currency availability mentioned by the agent during the call."
    )
    alternative_suggested   : Literal["yes", "no"]  = Field(
        description="Whether an alternative was suggested by the agent during the call."
    )
    alternative_type   : Literal["Forex Card", "Remittance", "Other Currency", "Visit Later", "NA"]  = Field(
        description="The type of alternative suggested by the agent during the call. 'NA' if not mentioned."
    )

    # Interaction quality
    negotiation_handled : Literal["yes", "no","NA"]  = Field(
        description="Whether the agent handled the Negotiation by the customer during the call. 'NA' if not mentioned."
    )
    rate_revised_after_negotiation : Literal["yes", "no", "NA"]  = Field(
        description="Whether the qouted rate was revised after negotiation during the call.'NA' if not mentioned."
    )
    customer_confusion_observed_by_agent : Literal["yes", "no", "NA"]  = Field(
        description="Whether the agent able to observe any confusion of the customer during the call. 'NA' if not mentioned."
    )
    agent_clarification_provided  : Literal["yes", "no", "NA"]  = Field(
        description="Whether the agent provided clarification on the observed confusions to the customer during the call.'NA' if not mentioned."
    )

    # Call Outcome
    customer_intent_at_end_of_call  : Literal["Will Visit","Will Call Back","Needs Follow-up","Not Interested","NA"]  = Field(
        description="Intention of the customer at the end of the call on follow up. 'NA' if not mentioned."
    )
    transaction_confirmed  : Literal["yes", "no","NA"]  = Field(
        description="Whether the customer have confirmed any transaction during the call. 'NA' if not mentioned."
    )

    # Compliance / Constraints Mentioned
    cash_limit_explained : Literal["yes", "no","NA"]  = Field(
        description="Whether the agent have explained cash limit to the customer. 'NA' if not mentioned."
    )
    payment_mode_explained  : Literal["yes", "no", "NA"]  = Field(
        description="The payment mode explained by the agent during the call. 'NA' if not mentioned."
    )
    regulatory_restriction_explained : Literal["yes", "no", "NA"]  = Field(
        description="Whether the agent explained regulatory restrictions to the customer during the call. 'NA' if not mentioned."
    )

class LeadParams(BaseModel):

    nature_of_the_call: Literal["inquiry", "follow_up", "negotiation", "complaint"] = Field(
        description=(
            "Primary purpose of the call. Choose:\n"
            "- 'inquiry': Customer asking about services, rates, or availability for the first time\n"
            "- 'follow_up': Customer calling back regarding a previous conversation or pending transaction\n"
            "- 'negotiation': Primary focus is on price negotiation or rate bargaining\n"
            "- 'complaint': Customer expressing dissatisfaction or raising concerns"
        )
    )

    customer_name: str = Field(
        description=(
            "Full name of the customer as mentioned in the call. "
            "Extract exactly as stated (e.g., 'Rajesh Kumar', 'Ms. Priya'). "
            "Use 'NA' only if the customer's name is never mentioned or referenced."
        )
    )
    
    customer_location: str = Field(
        description=(
            "Geographic location of the customer mentioned during the call "
            "(e.g., 'Mumbai', 'Bangalore - Koramangala', 'Delhi NCR'). "
            "Use 'NA' if location is not discussed."
        )
    )
    
    service_inquired: str = Field(
        description=(
            "Specific  service the customer is asking about. Be precise and include details: Example:\n"
            "- Currency exchange (specify currency: 'USD to INR', 'EUR purchase')\n"
            "- Forex card (mention type: 'Multi-currency Forex Card', 'Travel Card')\n"
            "- Remittance service (specify: 'International Wire Transfer', 'Education Remittance')\n"
            "Use 'NA' only if no specific service is discussed."
        )
    )
    
    amount_requested: str = Field(
        description=(
            "The monetary amount requested by the customer. Include currency and value "
            "(e.g., '5000 USD', 'INR 400000', '2000 Euros'). "
            "If a range is mentioned, capture it (e.g., '3000-5000 USD'). "
            "Use 'NA' if no amount is specified."
        )
    )
    
    travel_or_usage_date: str = Field(
        description=(
            "Date or timeframe when the customer needs the forex service. "
            "Extract as mentioned: specific dates ('15th March', 'June 10, 2024'), "
            "relative timeframes ('next week', 'in 3 days', 'by Friday'), "
            "or general periods ('early April', 'month-end'). "
            "Use 'NA' if timing is not discussed."
        )
    )
    
    # Pricing & Charges
    price_quoted_by_agent: str = Field(
        description=(
            "Exchange rate or price quoted by the agent. Include the rate format "
            "(e.g., '83.50 per USD', 'EUR at 89.75', '92.3 rupees per dollar'). "
            "If multiple rates are quoted, capture the final/main quote. "
            "Use 'NA' if no price is provided by the agent."
        )
    )
    
    charges_explained: Literal["yes", "no"] = Field(
        description=(
            "Indicates whether the agent explained the breakdown or structure of charges "
            "(service fees, GST, total cost, etc.). Choose 'yes' if any charge explanation "
            "was provided, 'no' if charges were not explained at all."
        )
    )
    
    service_charge_mentioned: Literal["yes", "no"] = Field(
        description=(
            "Indicates if the agent explicitly mentioned service charges/fees "
            "(separate from the exchange rate). Choose 'yes' if service charge "
            "is discussed, 'no' if not mentioned."
        )
    )
    
    gst_mentioned: Literal["yes", "no"] = Field(
        description=(
            "Indicates whether GST (Goods and Services Tax) was mentioned or discussed "
            "as part of the pricing. Choose 'yes' if GST is referenced, 'no' otherwise."
        )
    )
    
    # Documentation & Process
    documentation_requirement_explained: Literal["yes", "no"] = Field(
        description=(
            "Indicates if the agent explained required documents for the transaction "
            "(e.g., passport, PAN card, visa, travel tickets, Form A2). "
            "Choose 'yes' if any documentation requirements were discussed, 'no' otherwise."
        )
    )
    
    # Availability & Alternatives
    currency_availability_status: Literal["available", "not_available", "partial", "NA"] = Field(
        description=(
            "Status of requested currency/service availability. Choose:\n"
            "- 'available': Fully available as requested\n"
            "- 'not_available': Not currently available\n"
            "- 'partial': Partially available (e.g., lower denomination, smaller quantity)\n"
            "- 'NA': Availability not discussed or not applicable"
        )
    )
    
    alternative_suggested: Literal["yes", "no"] = Field(
        description=(
            "Indicates if the agent suggested any alternative solution when the "
            "original request couldn't be fully met. Choose 'yes' if alternatives "
            "were offered, 'no' if no alternatives were suggested."
        )
    )
    
    alternative_type: Literal["Forex Card", "Remittance", "Other Currency", "Visit Later", "NA"] = Field(
        description=(
            "Type of alternative solution suggested by the agent. Choose:\n"
            "- 'Forex Card': Suggested forex/travel card instead of cash\n"
            "- 'Remittance': Suggested wire transfer or remittance service\n"
            "- 'Other Currency': Suggested different currency denomination or type\n"
            "- 'Visit Later': Suggested customer return at a different time\n"
            "- 'NA': No alternative suggested or not applicable"
        )
    )

    # Interaction Quality
    negotiation_handled: Literal["yes", "no"] = Field(
        description=(
            "Indicates if the customer attempted to negotiate rates/pricing and "
            "whether the agent engaged with this negotiation. Choose:\n"
            "- 'yes': Customer attempted negotiation and agent responded to negotiation attempt\n"
            "- 'no': No negotiation attempt was made by the customer"
        )
    )
    
    rate_revised_after_negotiation: Literal["yes", "no", "NA"] = Field(
        description=(
            "Indicates if the quoted rate was changed following negotiation. Choose:\n"
            "- 'yes': Agent offered a revised/better rate after negotiation\n"
            "- 'no': Rate remained unchanged despite negotiation\n"
            "- 'NA': No negotiation occurred or not applicable"
        )
    )
    
    customer_confusion_observed_by_agent: Literal["yes", "no", "NA"] = Field(
        description=(
            "Indicates if the agent identified or acknowledged customer confusion, "
            "misunderstanding, or need for clarification during the call. "
            "Choose:\n"
            "- 'yes': Agent recognized customer confusion\n"
            "- 'no': confusion was not observed/acknowledged\n"
            "- 'NA': No confusion occurred "
        )
    )
    
    agent_clarification_provided: Literal["yes", "no", "NA"] = Field(
        description=(
            "Indicates if the agent provided clear explanations or clarifications "
            "in response to customer confusion captured previously. Choose:\n"
            "NA if customer_confusion_observed_by_agent is 'no' or 'NA'. Otherwise, choose:\n"
            "- 'yes': Agent provided clarification or detailed explanation\n"
            "- 'no': Agent did not clarify despite customer confusion\n"
            "- 'NA': No confusion occurred or not applicable"
        )
    )
    
    # Lead & Follow-up 
    contact_details_collected: Literal["yes", "no"] = Field(
        description=(
            "Indicates if the agent collected customer contact information during the call "
            "(phone number, email, WhatsApp number, etc.). Choose:\n"
            "- 'yes': Agent asked for and collected contact details\n"
            "- 'no': No contact information was collected during the call"
        )
    )
    
    whatsapp_followup_offered: Literal["yes", "no"] = Field(
        description=(
            "Indicates if the agent offered or promised to send information/follow-up "
            "via WhatsApp. Look for phrases like 'I'll send you the details on WhatsApp', "
            "'Let me WhatsApp you the rate', 'I'll share the documents on WhatsApp'. Choose:\n"
            "- 'yes': Agent explicitly offered or promised WhatsApp follow-up\n"
            "- 'no': No WhatsApp follow-up was offered or mentioned"
        )
    )
    
    callback_promised: Literal["yes", "no"] = Field(
        description=(
            "Indicates if the customer promised to call the agent back. "
            "Look for commitments like 'I'll call you tomorrow', 'Let me check and call you back', "
            "'I'll get back to you in an hour'. Choose:\n"
            "- 'yes': Customer committed to calling back\n"
            "- 'no': No callback was promised by the customer"
        )
    )
    
    branch_visit_confirmed: Literal["yes", "no"] = Field(
        description=(
            "Indicates if the customer explicitly confirmed they will visit the branch/office. "
            "Look for definite commitments like 'I'll come today at 3 PM', 'Yes, I'll visit tomorrow', "
            "Choose:\n"
            "- 'yes': Customer gave a clear confirmation of branch visit\n"
            "- 'no': Customer did not confirm a branch visit (including 'maybe', 'I'll try', or no mention)"
        )
    )
    
    currency_rate_blocking_requested: Literal["yes", "no"] = Field(
        description=(
            "Indicates if the customer requested to block/lock the current exchange rate "
            "or reserve currency at the quoted rate. Look for requests like 'Can you hold this rate?', "
            "'Block 5000 USD at this rate for me', 'Reserve the currency'. Choose:\n"
            "- 'yes': Customer explicitly requested rate blocking or currency reservation\n"
            "- 'no': No such request was made by the customer"
        )
    )

    # Call Outcome
    customer_intent_at_end_of_call: Literal["Will Visit", "Will Call Back", "Needs Follow-up", "Not Interested", "NA"] = Field(
        description=(
            "Customer's stated intention or commitment at call conclusion. Choose:\n"
            "- 'Will Visit': Customer confirmed they will visit branch/location\n"
            "- 'Will Call Back': Customer said they will call again later\n"
            "- 'Needs Follow-up': Agent or customer mentioned need for follow-up action\n"
            "- 'Not Interested': Customer expressed lack of interest or declined service\n"
            "- 'NA': Intent was not clearly stated or discussed"
        )
    )
    
    transaction_confirmed: Literal["yes", "no", "NA"] = Field(
        description=(
            "Indicates if a transaction was confirmed or booked during the call. Choose:\n"
            "- 'yes': Transaction explicitly confirmed, booked, or committed\n"
            "- 'no': Call ended without transaction confirmation\n"
            "- 'NA': Unable to determine or not applicable (e.g., complaint calls)"
        )
    )

    # Compliance & Regulatory Information
    cash_limit_explained: Literal["yes", "no", "NA"] = Field(
        description=(
            "Indicates if the agent explained regulatory cash limits for forex transactions "
            "(e.g., USD 3000 cash limit for travel). Choose:\n"
            "- 'yes': Cash limits were explained\n"
            "- 'no': Cash limits were not mentioned\n"
            "- 'NA': Not applicable to this transaction type"
        )
    )
    
    payment_mode_explained: Literal["yes", "no", "NA"] = Field(
        description=(
            "Indicates if the agent explained accepted payment methods "
            "(e.g., cash, card, UPI, bank transfer). Choose:\n"
            "- 'yes': Payment modes were discussed or explained\n"
            "- 'no': Payment modes were not mentioned\n"
            "- 'NA': Not relevant to the call context"
        )
    )
    
    regulatory_restriction_explained: Literal["yes", "no", "NA"] = Field(
        description=(
            "Indicates if the agent explained any RBI regulations, LRS limits, "
            "purpose codes, or other compliance requirements. Choose:\n"
            "- 'yes': Regulatory restrictions or requirements were explained\n"
            "- 'no': No regulatory information was shared\n"
            "- 'NA': Not applicable to this call"
        )
    )


class QualityTest(BaseModel):
    opening_and_introduction: float = Field(
        description="Give Score for opening and introduction out of 5"
    )
    opening_and_introduction_reason: str = Field(
        description="Give Reason for opening and introduction score"
    )

    active_listening_and_understanding: float = Field(
        description="Give Score for active listening and understanding out of 10"
    )
    active_listening_and_understanding_reason: str = Field(
        description="Give Reason for active listening and understanding score"
    )

    product_or_process_knowledge: float = Field(
        description="Give Score for product or process knowledge out of 15"
    )
    product_or_process_knowledge_reason: str = Field(
        description="Give Reason for product or process knowledge score"
    )

    tone_and_attitude: float = Field(
        description="Give Score for tone and attitude out of 10"
    )
    tone_and_attitude_reason: str = Field(
        description="Give Reason for tone and attitude score"
    )

    problem_resolution: float = Field(
        description="Give Score for problem resolution out of 20"
    )
    problem_resolution_reason: str = Field(
        description="Give Reason for problem resolution score"
    )

    objection_handling: float = Field(
        description="Give Score for objection handling out of 10"
    )
    objection_handling_reason: str = Field(
        description="Give Reason for objection handling score"
    )

    professionalism_and_etiquette: float = Field(
        description="Give Score for professionalism and etiquette out of 10"
    )
    professionalism_and_etiquette_reason: str = Field(
        description="Give Reason for professionalism and etiquette score"
    )

    cross_selling: float = Field(
        description="Give Score for cross selling out of 10"
    )
    cross_selling_reason: str = Field(
        description="Give Reason for cross selling score"
    )

    wrap_up_and_next_steps: float = Field(
        description="Give Score for wrap up and next steps out of 10"
    )
    wrap_up_and_next_steps_reason: str = Field(
        description="Give Reason for wrap up and next steps score"
    )

    overall_feedback: str = Field(
        description="Provide overall feedback for the call quality"
    )
