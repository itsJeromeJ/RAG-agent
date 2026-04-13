from teacher import teacher_agent
from student import student_agent 
from question import question_agent
from validate import ValidationAgent
import traceback
import json


def student_brain(query: str, history: dict, language: str, user_id: str):
    try:
        agent = student_agent(history,language,username=user_id)
        response = agent.run(input=query).to_json()
        raw = json.loads(response)["content"]
        return raw

    except Exception as e:
        return {
            "responseCode": 500,
            "responseResult": {
                "isRepeat": 0,
                "response": f"Error running agent: {str(traceback.format_exc())}"
            }
        }




def teacher_brain(query: str, history: dict, language: str, user_id: str):
    try:
        agent = teacher_agent(history,language,username=user_id)
        response = agent.run(input=query).to_json()
        raw = json.loads(response)["content"]
        return raw

    except Exception as e:
        return {
            "responseCode": 500,
            "responseResult": {
                "isRepeat": 0,
                "response": f"Error running agent: {str(traceback.format_exc())}"
            }
        }
    

def question_brain(user_id: str):
    try:
        agent = question_agent(user_id)
        response = agent.run(input="Generate questions").to_json()
        raw = json.loads(response)["content"]
        return raw

    except Exception as e:
        return {
            "responseCode": 500,
            "responseResult": {
                "response": f"Error running agent: {str(traceback.format_exc())}"
            }
        }
################################### handle this
def validation_brain(agent_input: dict):
    try:
        agent = ValidationAgent(agent_input)
        response = agent.run(input="evaluate the answers").to_json()
        raw = json.loads(response)["content"]
        return raw

    except Exception as e:
        return {
            "responseCode": 500,
            "responseResult": {
                "response": f"Error running agent: {str(traceback.format_exc())}"
            }
        }