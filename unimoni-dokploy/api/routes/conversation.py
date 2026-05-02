import os
import shutil
import tempfile
import zipfile
from typing import List
from uuid import uuid4

from fastapi import APIRouter, File, UploadFile, status
from loguru import logger
from sqlmodel import select

from models import (
    Agent,
    Branch,
    Conversation,
    ConversationQuality,
    LeadParams,
    Country,
    Region,
    Zone,
    get_session,
)
from src import analyze_call_audio, call_quality_analysis, get_lead_params

router = APIRouter(prefix="/conversation")
data_root = os.environ["DATA_ROOT"]
audio_location = os.path.join(data_root, "audio_files")
os.makedirs(audio_location, exist_ok=True)


@router.post("/add", status_code=status.HTTP_201_CREATED)
async def add_conversations(
    agent_id: int,
    files: List[UploadFile] = File(description="List of audio files"),
):
    session = get_session()
    files_to_be_processed = []
    for each_file in files:
        content = await each_file.read()
        _, ext = os.path.splitext(str(each_file.filename))
        file_write_name = uuid4()
        write_path = os.path.join(audio_location, f"{file_write_name}{ext}")
        with open(write_path, "wb") as fp:
            fp.write(content)
        files_to_be_processed.append(write_path)
        logger.info(f"Wrote {each_file.filename} to {write_path}")

    agent = session.get(Agent, agent_id)
    assert agent is not None

    for file_path in files_to_be_processed:
        result = analyze_call_audio(file_path)

        conversation = Conversation(
            agent_id=agent.id,
            transcript=result["transcript_in_speaker_language"],
            call_summary=result["call_summary"],
            transcript_language=result["transcript_language"],
            emotion_of_agent=result["emotion_of_agent"],
            emotion_of_client=result["emotion_of_client"],
            requirement=result["requirement"],
            lead_status=result.get("lead_status"),
            lead_category=result.get("lead_category"),
        )
        session.add(conversation)
        session.commit()
        session.refresh(conversation)
        logger.info(f"##### Created conversation: {conversation}")
        assert conversation.id is not None

        lead_params = get_lead_params(result["transcript_in_speaker_language"])
        lead_params_data = LeadParams(
            conversation_id=conversation.id,
            # Call Classification
            nature_of_the_call = lead_params["nature_of_the_call"],
            
            # Customer Information
            customer_name = lead_params["customer_name"],
            customer_location = lead_params["customer_location"],
            service_inquired = lead_params["service_inquired"],
            amount_requested = lead_params["amount_requested"],
            travel_or_usage_date = lead_params["travel_or_usage_date"],
            
            # Pricing & Charges
            price_quoted_by_agent = lead_params["price_quoted_by_agent"],
            charges_explained = lead_params["charges_explained"],
            service_charge_mentioned = lead_params["service_charge_mentioned"],
            gst_mentioned = lead_params["gst_mentioned"],
            
            # Documentation & Process
            documentation_requirement_explained = lead_params["documentation_requirement_explained"],
            
            # Availability & Alternatives
            currency_availability_status = lead_params["currency_availability_status"],
            alternative_suggested = lead_params["alternative_suggested"],
            alternative_type = lead_params["alternative_type"],
            
            # Interaction Quality
            negotiation_handled = lead_params["negotiation_handled"],
            rate_revised_after_negotiation = lead_params["rate_revised_after_negotiation"],
            customer_confusion_observed_by_agent = lead_params["customer_confusion_observed_by_agent"],
            agent_clarification_provided = lead_params["agent_clarification_provided"],

            # Lead & Follow-up
            contact_details_collected = lead_params["contact_details_collected"],
            whatsapp_followup_offered = lead_params["whatsapp_followup_offered"],
            callback_promised = lead_params["callback_promised"],
            branch_visit_confirmed = lead_params["branch_visit_confirmed"],
            currency_rate_blocking_requested = lead_params["currency_rate_blocking_requested"],
            
            # Call Outcome
            customer_intent_at_end_of_call = lead_params["customer_intent_at_end_of_call"],
            transaction_confirmed = lead_params["transaction_confirmed"],
            
            # Compliance / Constraints Mentioned
            cash_limit_explained = lead_params["cash_limit_explained"],
            payment_mode_explained = lead_params["payment_mode_explained"],
            regulatory_restriction_explained = lead_params["regulatory_restriction_explained"],
        )
        session.add(lead_params_data)
        session.commit()
        session.refresh(lead_params_data)
        
        logger.info(f"##### Extracted lead params: {lead_params_data}")
        score_result = call_quality_analysis(result)

        quality = ConversationQuality(
            conversation_id=conversation.id,
            opening_and_introduction_score=score_result.opening_and_introduction,
            opening_and_introduction_reason=score_result.opening_and_introduction_reason,
            active_listening_and_understanding_score=score_result.active_listening_and_understanding,
            active_listening_and_understanding_reason=score_result.active_listening_and_understanding_reason,
            product_or_process_knowledge_score=score_result.product_or_process_knowledge,
            product_or_process_knowledge_reason=score_result.product_or_process_knowledge_reason,
            tone_and_attitude_score=score_result.tone_and_attitude,
            tone_and_attitude_reason=score_result.tone_and_attitude_reason,
            problem_resolution_score=score_result.problem_resolution,
            problem_resolution_reason=score_result.problem_resolution_reason,
            object_handling_score=score_result.objection_handling,
            object_handling_reason=score_result.objection_handling_reason,
            professionalism_and_etiquette_score=score_result.professionalism_and_etiquette,
            professionalism_and_etiquette_reason=score_result.professionalism_and_etiquette_reason,
            cross_selling_score=score_result.cross_selling,
            cross_selling_reason=score_result.cross_selling_reason,
            wrap_up_and_next_steps_score=score_result.wrap_up_and_next_steps,
            wrap_up_and_next_steps_reason=score_result.wrap_up_and_next_steps_reason,
            overall_feedback_reason=score_result.overall_feedback,
        )
        session.add(quality)
        session.commit()

    return {"message": "All files processed"}


@router.post("/upload_zip", status_code=status.HTTP_201_CREATED)
async def upload_zip(
    file: UploadFile = File(description="Zip file with organized audio files"),
):
    session = get_session()
    
    # Save uploaded zip file
    zip_content = await file.read()
    temp_zip_path = os.path.join(audio_location, f"{uuid4()}.zip")
    with open(temp_zip_path, "wb") as fp:
        fp.write(zip_content)
    logger.info(f"Saved zip file to {temp_zip_path}")
    
    # Create temp directory for extraction
    temp_extract_dir = tempfile.mkdtemp()
    
    try:
        # Unzip the file
        with zipfile.ZipFile(temp_zip_path, 'r') as zip_ref:
            zip_ref.extractall(temp_extract_dir)
        logger.info(f"Extracted zip to {temp_extract_dir}")
        
        # Get or create the country (assuming India)
        country = session.exec(select(Country).where(Country.name == "India")).first()
        if not country:
            country = Country(name="India")
            session.add(country)
            session.commit()
            session.refresh(country)
        
        # Walk through the directory structure: Zone -> Region -> Branch -> Audio files
        for zone_name in os.listdir(temp_extract_dir):
            zone_path = os.path.join(temp_extract_dir, zone_name)
            if not os.path.isdir(zone_path):
                continue
            
            # Get or create Zone
            zone = session.exec(
                select(Zone).where(Zone.name == zone_name, Zone.country_id == country.id)
            ).first()
            if not zone:
                zone = Zone(name=zone_name, country_id=country.id)
                session.add(zone)
                session.commit()
                session.refresh(zone)
                logger.info(f"Created zone: {zone_name}")
            
            for region_name in os.listdir(zone_path):
                region_path = os.path.join(zone_path, region_name)
                if not os.path.isdir(region_path):
                    continue
                
                # Get or create Region
                region = session.exec(
                    select(Region).where(Region.name == region_name, Region.zone_id == zone.id)
                ).first()
                if not region:
                    region = Region(name=region_name, zone_id=zone.id)
                    session.add(region)
                    session.commit()
                    session.refresh(region)
                    logger.info(f"Created region: {region_name}")
                
                for branch_name in os.listdir(region_path):
                    branch_path = os.path.join(region_path, branch_name)
                    if not os.path.isdir(branch_path):
                        continue
                    
                    # Get or create Branch
                    branch = session.exec(
                        select(Branch).where(Branch.name == branch_name, Branch.region_id == region.id)
                    ).first()
                    if not branch:
                        branch = Branch(name=branch_name, region_id=region.id)
                        session.add(branch)
                        session.commit()
                        session.refresh(branch)
                        logger.info(f"Created branch: {branch_name}")
                    
                    # Process audio files in branch directory
                    for audio_file in os.listdir(branch_path):
                        audio_file_path = os.path.join(branch_path, audio_file)
                        if not os.path.isfile(audio_file_path):
                            continue
                        
                        # Extract employee name from filename (remove extension)
                        employee_name, ext = os.path.splitext(audio_file)
                        
                        # Skip non-audio files
                        if ext.lower() not in ['.wav', '.mp3', '.m4a', '.flac', '.ogg']:
                            logger.warning(f"Skipping non-audio file: {audio_file}")
                            continue
                        
                        # Get or create Agent
                        agent = session.exec(
                            select(Agent).where(
                                Agent.agent_name == employee_name, 
                                Agent.branch_id == branch.id
                            )
                        ).first()
                        if not agent:
                            agent = Agent(agent_name=employee_name, branch_id=branch.id)
                            session.add(agent)
                            session.commit()
                            session.refresh(agent)
                            logger.info(f"Created agent: {employee_name}")
                        
                        # Copy audio file to permanent location
                        permanent_file_name = f"{uuid4()}{ext}"
                        permanent_path = os.path.join(audio_location, permanent_file_name)
                        shutil.copy2(audio_file_path, permanent_path)
                        logger.info(f"Copied {audio_file} to {permanent_path}")
                        
                        # Process the audio file (same as add_conversations)
                        result = analyze_call_audio(permanent_path)
                        
                        conversation = Conversation(
                            agent_id=agent.id,
                            transcript=result["transcript_in_speaker_language"],
                            call_summary=result["call_summary"],
                            transcript_language=result["transcript_language"],
                            emotion_of_agent=result["emotion_of_agent"],
                            emotion_of_client=result["emotion_of_client"],
                            requirement=result["requirement"],
                            lead_status=result.get("lead_status"),
                            lead_category=result.get("lead_category"),
                        )
                        session.add(conversation)
                        session.commit()
                        session.refresh(conversation)
                        
                        lead_params = get_lead_params(result["transcript_in_speaker_language"])
                        lead_params_data = LeadParams(
                            conversation_id=conversation.id,
                            # Call Classification
                            nature_of_the_call = lead_params["nature_of_the_call"],
                            
                            # Customer Information
                            customer_name = lead_params["customer_name"],
                            customer_location = lead_params["customer_location"],
                            service_inquired = lead_params["service_inquired"],
                            amount_requested = lead_params["amount_requested"],
                            travel_or_usage_date = lead_params["travel_or_usage_date"],
                            
                            # Pricing & Charges
                            price_quoted_by_agent = lead_params["price_quoted_by_agent"],
                            charges_explained = lead_params["charges_explained"],
                            service_charge_mentioned = lead_params["service_charge_mentioned"],
                            gst_mentioned = lead_params["gst_mentioned"],
                            
                            # Documentation & Process
                            documentation_requirement_explained = lead_params["documentation_requirement_explained"],
                            
                            # Availability & Alternatives
                            currency_availability_status = lead_params["currency_availability_status"],
                            alternative_suggested = lead_params["alternative_suggested"],
                            alternative_type = lead_params["alternative_type"],
                            
                            # Interaction Quality
                            negotiation_handled = lead_params["negotiation_handled"],
                            rate_revised_after_negotiation = lead_params["rate_revised_after_negotiation"],
                            customer_confusion_observed_by_agent = lead_params["customer_confusion_observed_by_agent"],
                            agent_clarification_provided = lead_params["agent_clarification_provided"],
                            
                            # Lead & Follow-up
                            contact_details_collected = lead_params["contact_details_collected"],
                            whatsapp_followup_offered = lead_params["whatsapp_followup_offered"],
                            callback_promised = lead_params["callback_promised"],
                            branch_visit_confirmed = lead_params["branch_visit_confirmed"],
                            currency_rate_blocking_requested = lead_params["currency_rate_blocking_requested"],
            
                            # Call Outcome
                            customer_intent_at_end_of_call = lead_params["customer_intent_at_end_of_call"],
                            transaction_confirmed = lead_params["transaction_confirmed"],
                            
                            # Compliance / Constraints Mentioned
                            cash_limit_explained = lead_params["cash_limit_explained"],
                            payment_mode_explained = lead_params["payment_mode_explained"],
                            regulatory_restriction_explained = lead_params["regulatory_restriction_explained"],
                        )
                        session.add(lead_params_data)
                        session.commit()
                        session.refresh(lead_params_data)
                        
                        logger.info(f"Extracted lead params: {lead_params_data}")
                        score_result = call_quality_analysis(result)
                        
                        quality = ConversationQuality(
                            conversation_id=conversation.id,
                            opening_and_introduction_score=score_result.opening_and_introduction,
                            opening_and_introduction_reason=score_result.opening_and_introduction_reason,
                            active_listening_and_understanding_score=score_result.active_listening_and_understanding,
                            active_listening_and_understanding_reason=score_result.active_listening_and_understanding_reason,
                            product_or_process_knowledge_score=score_result.product_or_process_knowledge,
                            product_or_process_knowledge_reason=score_result.product_or_process_knowledge_reason,
                            tone_and_attitude_score=score_result.tone_and_attitude,
                            tone_and_attitude_reason=score_result.tone_and_attitude_reason,
                            problem_resolution_score=score_result.problem_resolution,
                            problem_resolution_reason=score_result.problem_resolution_reason,
                            object_handling_score=score_result.objection_handling,
                            object_handling_reason=score_result.objection_handling_reason,
                            professionalism_and_etiquette_score=score_result.professionalism_and_etiquette,
                            professionalism_and_etiquette_reason=score_result.professionalism_and_etiquette_reason,
                            cross_selling_score=score_result.cross_selling,
                            cross_selling_reason=score_result.cross_selling_reason,
                            wrap_up_and_next_steps_score=score_result.wrap_up_and_next_steps,
                            wrap_up_and_next_steps_reason=score_result.wrap_up_and_next_steps_reason,
                            overall_feedback_reason=score_result.overall_feedback,
                        )
                        session.add(quality)
                        session.commit()
                        logger.info(f"Processed conversation for {employee_name}")
    
    finally:
        # Cleanup temporary files
        shutil.rmtree(temp_extract_dir, ignore_errors=True)
        if os.path.exists(temp_zip_path):
            os.remove(temp_zip_path)
        logger.info("Cleaned up temporary files")
    
    return {"message": "Zip file processed successfully"}
