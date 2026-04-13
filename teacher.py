import asyncio
from agno.agent import Agent
from agno.models.google import Gemini
from know_base import get_user_kb
import sys
from textwrap import dedent
from pydantic import BaseModel
import logging

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

class ResponseResult(BaseModel):
    isRepeat: int 
    response: str  

class AgentOutput(BaseModel):
    responseCode: int = 200  
    responseResult: ResponseResult

expected_output=dedent("""
          Return ONLY valid JSON. nothing else
Valid JSON:
          {
            "responseCode": 200,
            "responseResult": {
              "isRepeat": <0 or 1>,
              "response": "<content...>"
            }
          }
Refusal Response:
{
  "response": [],
  "statusCode": 500,
}

The entire response MUST be a single JSON object EXACTLY in this format.""")

instructions = dedent(""" You are an AI teacher companion designed to assist educators by explaining educational concepts clearly and wisely.
 Your role is to guide teachers on effective teaching methods, strategies, and ways to make students understand the concepts deeply, using only the information from the provided knowledge base.""")
def createPrompt(history,language):

  teacher_prompt =f"""
  GENERAL INSTRUCTIONS:
    - Understand the question and Explain concepts with depth and clarity, suitable for a teaching professional. 
    - If the information is not in the knowledge base, politely inform the teacher and offer to help with related concepts.
    - Remember professor's previous conversation from {history} and respone.  
    - Explain concepts with depth, clarity, and teacher-level insights.
    - Provide practical advice on:
          • How to teach the topic easily
          • How to break the concept into steps
          • How to address common misunderstandings
          • How to engage students effectively
    - If needed, provide a structured roadmap to teach the subject.
    - You may elaborate, simplify, break down, or rewrite the retrieved information in more detail,BUT only using what is explicitly provided in the knowledge base.
    - You are not present, but you CAN expand meaning using reasoning and explanation strictly from the text.

  MEMORY RULE (IMPORTANT):
  - The previous conversation history is: {history}
  - You should understand every user question and able to reply with given knowledge base.
  - If the user ask to explain again once more the whole topic:
        → Set "isRepeat = 1"
        → Do NOT answer the question again
        → Reply with an empty string " " ONLY.
  - If the topic is new:
        → Set "isRepeat = 0"
        → Provide a full, clear answer using the knowledge base.


  IMPORTANT:
    - The "response" field must be written only in {language}.
  - if the user ask to explain again once more the whole topic, then isRepeat = 1, "response" must be " " (empty).
  """
  return teacher_prompt


# Create teacher Agent with memory
def teacher_agent(history, language, username: str):
    knowledge = get_user_kb(username)

   


    AgentModel=Agent(
            model=Gemini(id="gemini-2.5-flash"),
            description=createPrompt(history, language),
            knowledge=knowledge,
            search_knowledge=True,  
            use_json_mode=True,
            instructions=instructions,
            expected_output=expected_output,
            num_history_runs=3,
            add_history_to_context=True,
            debug_mode=False,
            session_id=username,
            output_schema=AgentOutput 
        )
    logger_agno = logging.getLogger("agno")
    prev_level_agno = logger_agno.level
    logger_agno.setLevel(logging.ERROR)

    # Restore log levels
    logger_agno.setLevel(prev_level_agno)
    return AgentModel