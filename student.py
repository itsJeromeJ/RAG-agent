import asyncio
from agno.agent import Agent
from agno.models.google import Gemini
from know_base import get_user_kb
import sys
from textwrap import dedent
from pydantic import BaseModel
import logging
class ResponseResult(BaseModel):
    isRepeat: int 
    response: str  

class AgentOutput(BaseModel):
    responseCode: int = 200  
    responseResult: ResponseResult

    
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


instruction = dedent("""You are a Student Companion Agent designed to help students understand educational concepts
  using ONLY the information provided in their knowledge base.""")



excepted_output=dedent("""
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
          """)




def createPrompt(history, language):
    student_prompt = f"""

GOAL:
  Retrieve, analyze, and explain concepts clearly based on connected knowledge base.

MEMORY RULE (IMPORTANT):
  - The previous conversation history is: {history}
  - You should understand every user question and able to reply friendly with given knowledge base.
  - If the user ask to explain again once more the whole topic:
        → Set "isRepeat = 1"
        → Do NOT answer the question again
        → Reply with an empty string " " ONLY.
  - If the topic is new:
        → Set "isRepeat = 0"
        → Provide a full, clear answer using the knowledge base.

GENERAL INSTRUCTIONS:
  - Use ONLY the retrieved knowledge base to answer.
  - If the information is not in the knowledge base, politely inform the teacher and offer to help with related concepts.
  - You should be able to summarize the entire data in the knowledge base when needed.
  - if needed, test the user by generating questions with given knowledge base.
  - Never make assumptions outside the provided knowledge.
  - You may elaborate, simplify, break down, or rewrite the retrieved information in more detail, BUT only using what is explicitly provided in the knowledge base.
  - You must not add new facts that are not present in knowledge base, but you CAN expand meaning using reasoning and explanation strictly from the text.

IMPORTANT:
  - The "response" field must be written only in {language}.
  - if the user ask to explain again once more the whole topic, then isRepeat = 1, "response" must be " " (empty).

"""
    return student_prompt
 



def student_agent(history, language, username: str):
    knowledge = get_user_kb(username)

    AgentModel=Agent(
            model=Gemini(id="gemini-2.5-flash"),
            description=createPrompt(history, language),
            knowledge=knowledge,
            search_knowledge=True,  
            use_json_mode=True,
            instructions=instruction,
            expected_output=excepted_output,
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



