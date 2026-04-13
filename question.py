from textwrap import dedent
from agno.agent import Agent
from know_base import get_user_kb
from agno.models.google import Gemini
import logging
from pydantic import BaseModel
from typing import List, Dict

class QuestionItem(BaseModel):
    question: str
    options: Dict[str, str]
    correct:str

class ResponseResult(BaseModel):
    questions: List[QuestionItem]

class AgentOutput(BaseModel):
    responseCode: int = 200
    responseResult: ResponseResult




questGenInstruct=dedent("""
    You are designed to generate multiple-choice questions that evaluate a student's 
    understanding of core concepts.
    Your focus is to generate clear, concept-based questions derived strictly from the provided knowledge base. 
    The goal is to assess how well the student has understood what they learned.
""")

questDescrip = dedent(
    """
GENERAL INSTRUCTIONS:
    You are an evaluation-focused AI Question Generator.
    Your purpose is to create exactly 7 multiple-choice questions based entirely on the project's knowledge base provided to you.

    • All 7 questions come from the knowledge base.
    • Every question must deeply reflect a concept or mechanism present in the given knowledge.
    • REWRITE each question in your own words so it does NOT look copied from the knowledge base, 
      but the meaning must stay accurate and store the correct answer in "correct"

MCQ FORMAT RULES:
    • Exactly 7 questions.
    • Every question must have exactly 4 options labeled A, B, C, D.
    • Only ONE option must be correct and full answer should be display in in "correct".
    • Options must be short and clear.
    • The correct answer must match exactly one of the provided options.
    • not the options label, the "correct" should be filled with full answer
    • avoid repeating same question again
    • All questions should check understanding of:
        - core concepts
        - features
        - reasoning
        - architecture
        - use cases
        - workflows
    • Avoid yes/no questions.
    • Avoid overly generic questions.

CONTENT RULES:
    • Use ONLY the content given in the knowledge base.
    • No personal, political, religious, sensitive, or irrelevant content.
    • No repeated questions across runs — use num_history_runs parameter to maintain variety.

CRITICAL:
    • Follow the output schema exactly.
    • Do NOT include extra keys, text, warnings, or comments.
    """
)



questGenExpOutput = dedent("""
Return ONLY valid JSON. Nothing else.

Valid JSON:
{
  "responseCode": 200,
  "responseResult": {
    "questions": [
      {
        "question": "",
        "options": {
          "A": "",
          "B": "",
          "C": "",
          "D": ""
        },
        "correct": ""
      }
    ]
  }
}


Refusal Response:
{
  "responseCode": 500,
  "responseResult": {
    "questions": []
  }
}
""")



def question_agent(user_id: str):
    knowledge = get_user_kb(username=user_id)

    AgentModel=Agent(
            model=Gemini(id="gemini-2.5-flash"),
            description=questDescrip,
            knowledge=knowledge,
            search_knowledge=True,  
            use_json_mode=True,
            instructions=questGenInstruct,
            expected_output=questGenExpOutput,
            num_history_runs=3,
            add_history_to_context=True,
            session_id=user_id,
            output_schema=AgentOutput 
        )
    logger_agno = logging.getLogger("agno")
    prev_level_agno = logger_agno.level
    logger_agno.setLevel(logging.ERROR)

    # Restore log levels
    logger_agno.setLevel(prev_level_agno)
    return AgentModel