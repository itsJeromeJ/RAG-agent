# app.py
from flask import Flask ,request,jsonify
from brain import student_brain, teacher_brain, question_brain, validation_brain
from know_base import  KnowledgeBaseAgent

app = Flask(__name__)

@app.route("/student", methods=["POST"])
def handle_student_route():
    try:
        if not request.is_json:
            return jsonify({"error": "Content-Type must be application/json"}), 400

        payload = request.get_json()
        common = payload.get("commonDetails", {})
        service = payload.get("serviceDetails", {})
        user_id = common.get("id")
        language_token = common.get("language_token", "en-US")
        query = service.get("userQuery")
        history = service.get("history",{} )
        
        if not user_id:
            return jsonify({"error": "commonDetails.id is required"}), 400
        if not query:
            return jsonify({"error": "serviceDetails.userQuery is required"}), 400

        result = student_brain(
            query=query,
            history=history,
            language=language_token,
            user_id=user_id,
        )
        return jsonify(result)

    except Exception as e:
        return jsonify({
            "responseCode": 500,
            "responseResult": {
                "isRepeat": 0,
                "response": f"Agent failure: {str(e)}"
            }
        }), 500




@app.route("/teacher", methods=["POST"])
def handle_teacher_route():

    try:
        if not request.is_json:
            return jsonify({"error": "Content-Type must be application/json"}), 400

        payload = request.get_json()
        common = payload.get("commonDetails", {})
        service = payload.get("serviceDetails", {})
        user_id = common.get("id")
        language_token = common.get("language_token", "en-US")
        query = service.get("userQuery")
        history = service.get("history",{} )

        if not user_id:
            return jsonify({"error": "commonDetails.id is required"}), 400
        if not query:
            return jsonify({"error": "serviceDetails.userQuery is required"}), 400

        result = teacher_brain(
            query=query,
            history=history,
            language=language_token,
            user_id=user_id,
        )
        return jsonify(result),200

    except Exception as e:
        return jsonify({
            "responseCode": 500,
            "responseResult": {
                "isRepeat": 0,
                "response": f"Agent failure: {str(e)}"
            }
        }), 500



@app.route("/upload_pdf", methods=["POST"])
def handle_upload_pdf():
    try:
        if not request.is_json:
            return jsonify({"error": "Content-Type must be application/json"}), 400

        payload = request.get_json()
        common = payload.get("commonDetails", {})
        service = payload.get("serviceDetails", {})
        user_id = common.get("id")
        docs_url = service.get("docsUrl", [])

        if not user_id:
            return jsonify({"error": "commonDetails.id is required"}), 400
        if not docs_url:
            return jsonify({"error": "serviceDetails.docsUrl is required"}), 400

        result = KnowledgeBaseAgent(username=user_id, docsUrl=docs_url)

        return jsonify(result), 200

    except Exception as e:
        return jsonify({"error": "Upload failed", "details": str(e)}), 500



@app.route("/question", methods=["POST"])
def handle_question():
    try:
        if not request.is_json:
            return jsonify({"error": "Content-Type must be application/json"}), 400

        payload = request.get_json()
        common = payload.get("commonDetails", {})
        user_id = common.get("id")

        if not user_id:
            return jsonify({"error": "commonDetails.id is required"}), 400
   

        result = question_brain(user_id)

        return jsonify(result), 200

    except Exception as e:
        return jsonify({"error details": str(e)}), 500
    

@app.route("/validate_answers", methods=["POST"])
def handle_validation():
    try:
        if not request.is_json:
            return jsonify({
                "error": "Content-Type must be application/json"
            }), 400

        payload = request.get_json()
        common = payload.get("commonDetails", {})
        service = payload.get("serviceDetails", {})
        user_id = common.get("id")
        question_answers = service.get("questionAnswer", [])
        score = service.get("score")
        total_score = service.get("totalscore")

        if not user_id:
            return jsonify({"error": "commonDetails.id is required"}), 400
        if not score or not total_score:
            return jsonify({"error": "serviceDetails info is required"}), 400

        for item in question_answers:
            question=item.get("question")
            userAnswer=item.get("userAnswer")
            correct=item.get("correct")
        cleaned_questions=[]
        cleaned_questions.append({
                "question": question,
                "userAnswer": userAnswer,
                "correctAnswer": correct
            })
        agent_input={
            "question":cleaned_questions,
            "score":score,
            "total_score":total_score
        }
        
        result = validation_brain(agent_input)

        return jsonify(result), 200

    except Exception as e:
        return jsonify({
            "error": "Validation failed",
            "details": str(e)
        }), 500