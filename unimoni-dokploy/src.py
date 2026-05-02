import base64
import json
import mimetypes
from typing import Dict

from dotenv import load_dotenv
from langchain_core.exceptions import OutputParserException
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import PydanticOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from loguru import logger

from data_models import CallAnalysis, LeadParams, QualityTest
from prompts import CustomChatPromptTemplate

load_dotenv()


def get_openai_llm(temperature=0):
    """Initializes and returns the ChatOpenAI model."""
    return ChatOpenAI(model="gpt-5-2025-08-07", temperature=temperature)


def get_gemini_llm(temperature=0):
    """Initializes and returns the ChatOpenAI model."""
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-pro",
        temperature=temperature,
        max_tokens=None,
        timeout=None,
        max_retries=2,
        # other params...
    )
    return llm


def get_openai_llm2(temperature=0):
    """Initializes and returns the ChatOpenAI model."""
    # Using 'gpt-3.5-turbo' as a suitable replacement for 'gemini-2.0-flash'
    return ChatOpenAI(model="gpt-4.1-2025-04-14", temperature=temperature)


# --- New Function for Call Analysis ---
def analyze_call(text: str):
    """
    Analyzes a call transcript to determine the customer's requirement
    and provides a complete summary.
    """
    llm = get_openai_llm(temperature=0)
    parser = PydanticOutputParser(pydantic_object=CallAnalysis)

    # Assuming you'll create a new prompt file for this
    prompt = CustomChatPromptTemplate.from_txt_file("prompts/call_analysis.txt")

    logger.debug(f"Analyzing call transcript: {text[:100]}...")

    chain = prompt | llm | parser

    try:
        response = chain.invoke(
            {
                "text": text,
                "format_instructions": parser.get_format_instructions(),
            }
        )
        return json.loads(response.json())
    except OutputParserException:
        logger.debug(text)
        logger.error("Parsing error in call analysis")
        return {"message": "Failed to analyze call"}


def analyze_call_audio(audio_file_path):
    logger.info(f"audio_file_path = {audio_file_path}")

    llm = get_gemini_llm()
    structured_llm = llm.with_structured_output(
        schema=CallAnalysis.model_json_schema()
    )

    # 2. Automatically identify audio_mime_type
    mime_type_tuple = mimetypes.guess_type(audio_file_path)
    audio_mime_type = mime_type_tuple[0] or "application/octet-stream"

    # 3. Proceed with file reading and encoding
    with open(audio_file_path, "rb") as audio_file:
        encoded_audio = base64.b64encode(audio_file.read()).decode("utf-8")

    with open("prompts/call_analysis_gemini.txt", "r") as f:
        system_prompt_content = f.read()

    system_message = SystemMessage(content=system_prompt_content)

    message = HumanMessage(
        content=[
            {
                "type": "media",
                "data": encoded_audio,
                "mime_type": audio_mime_type,  # Use the automatically guessed type
            },
        ]
    )
    response = structured_llm.invoke([system_message, message])
    logger.info(f"response = {response}")
    return response


def get_lead_params(metadata: Dict):

    llm = get_gemini_llm()
    structured_llm = llm.with_structured_output(
        schema=LeadParams.model_json_schema()
    )


    system_prompt_content = """
    
    You are an expert call analyst specializing in financial services customer interactions. 
    Your task is to analyze call transcriptions between customers and service agents, extracting structured information according to the LeadParams data model.

        ## Your Role & Expertise

        You have deep knowledge of:
        - Forex services, currency exchange, and travel money products
        - Indian regulatory framework (RBI guidelines, LRS limits, Form A2 requirements)
        - Customer service quality assessment
        - Sales and negotiation dynamics
        - Financial services compliance requirements

        ## Analysis Guidelines

        ### 1. **Accuracy & Precision**
        - Extract information EXACTLY as mentioned in the transcription
        - Do not infer or assume information that isn't explicitly stated
        - Use 'NA' only when information is truly absent, not when it's unclear
        - For ambiguous cases, choose the most reasonable interpretation based on context

        ### 2. **Contextual Understanding**
        - Read the entire conversation before making classifications
        - Understand the flow: what triggered the call, how it progressed, how it concluded
        - Consider implicit information (e.g., if customer says "I'll come tomorrow," mark customer_intent_at_end_of_call as "Will Visit")
        - Distinguish between agent statements and customer statements

    Your analysis will be used for:
    - Agent performance evaluation
    - Customer service quality improvement
    - Sales process optimization
    - Compliance monitoring

    Accuracy and consistency are paramount.

    You must respond with a valid JSON object that matches the LeadParams schema exactly.
    
    """
    system_message = SystemMessage(content=system_prompt_content)

    message = HumanMessage(
        content= f"{json.dumps(metadata)}"
    )
    response = structured_llm.invoke([system_message, message])
    # logger.info(f"response = {response}")
    return response


def call_quality_analysis(call_metadata: dict) -> QualityTest:
    p = "Scoring.json"
    with open(p, "r") as fp:
        evaluation_parameter_josn = json.load(fp)

    llm = get_openai_llm2(temperature=0)
    parser = PydanticOutputParser(pydantic_object=QualityTest)

    prompt = CustomChatPromptTemplate.from_txt_file(
        "prompts/agent_call_score.txt"
    )

    chain = prompt | llm | parser

    response = chain.invoke(
        {
            "evaluation_parameter": evaluation_parameter_josn,
            "format_instructions": parser.get_format_instructions(),
            "call_metadata": call_metadata,
        }
    )
    return response
