from textwrap import dedent
from know_base import get_user_kb
from agno.agent import Agent
from agno.models.google import Gemini
from typing import List
from pydantic import BaseModel
import logging
class ResultItem(BaseModel): 
    weakTopics:List[str]  
    improvementAdvice:List[str]

class ResponseResult(BaseModel):
    results: ResultItem

class AgentOutput(BaseModel):
    responseCode: int
    responseResult: ResponseResult


validateInstruct = dedent("""
You are an Answer Validation Agent designed to evaluate a user's answers.
Your primary responsibility is to generate structured feedback based on the user's overall performance.
""")


def prompt(agent_input):
    validateDescrpit =f"""
    CORE RESPONSIBILITY:
        1. Analyze the user's performance using ONLY the provided data: {agent_input}.
        2. Identify weakTopics by looking at the questions where userAnswer != correct.
        3. Provide improvementAdvice:
            - short, punchy sentences
            - 5 to 6 words each
            - directly related to the mistakes made
        4. Do not infer anything outside the provided answers.

    IMPORTANT INSTRUCTIONS:
        - All outputs must follow the exact JSON schema defined in expected_output.
        - If input is missing or malformed, return a general error response with statusCode 500.
        - No extra text, commentary, or explanation outside JSON.

    RULES:
        1. Return only valid JSON matching the schema.
        2. Never include personal commentary or phrases like "As an AI model".
        3. Strictly adhere to output format and field names.
    """
    
    return validateDescrpit



expected_output=dedent("""
          Return ONLY valid JSON. nothing else
Valid JSON:
        {
  "responseCode": 200,
  "responseResult": {
    "results": {
      "weakTopics": ["Thai Curry Origins","..."],
      "improvementAdvice": ["...", "...", "..."]
    }
  }
}

          
Refusal Response:
{
  "response": [],
  "statusCode": 500,
}""")

############### this too
def ValidationAgent(agent_input: dict):

    AgentModel=Agent(
            model=Gemini(id="gemini-2.5-flash"),
            description=prompt(agent_input),
            use_json_mode=True,
            instructions=validateInstruct,
            expected_output=expected_output,
            output_schema=AgentOutput 
        )
    logger_agno = logging.getLogger("agno")
    prev_level_agno = logger_agno.level
    logger_agno.setLevel(logging.ERROR)

    # Restore log levels
    logger_agno.setLevel(prev_level_agno)
    return AgentModel