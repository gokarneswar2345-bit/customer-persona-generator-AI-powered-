from flask import Flask, render_template, request, jsonify
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv

# 1. Load the .env file hidden securely
load_dotenv()

app = Flask(__name__)
app.secret_key = "supersecretkey123"

# 2. Leave this empty! It automatically finds GEMINI_API_KEY from your .env file
client = genai.Client()


def generate_customer_persona(attributes):
    prompt = f"""
    You are an expert marketing intelligence AI system. Analyze the following customer attributes:
    - Age: {attributes.get('age')}
    - Gender: {attributes.get('gender')}
    - Profession: {attributes.get('profession')}
    - Core Interests: {attributes.get('interests')}
    - Spending Behavior: {attributes.get('spending_behavior')}
    - Shopping Style: {attributes.get('shopping_style')}
    - Preferred Platform: {attributes.get('preferred_platform')}
    
    Generate a realistic customer persona profile matching the structured keys.
    """

    response_schema = {
        "type": "OBJECT",
        "properties": {
            "persona_concept_name": {"type": "STRING"},
            "behavioral_patterns_summary": {"type": "STRING"},
            "audience_segmentation": {"type": "STRING"},
            "core_goals": {"type": "ARRAY", "items": {"type": "STRING"}},
            "key_challenges": {"type": "ARRAY", "items": {"type": "STRING"}},
            "actionable_campaigns": {"type": "ARRAY", "items": {"type": "STRING"}},
            "channel_insight": {"type": "STRING"}
        },
        "required": ["persona_concept_name", "behavioral_patterns_summary", "audience_segmentation", "core_goals", "key_challenges", "actionable_campaigns", "channel_insight"]
    }

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=response_schema
        )
    )
    
    return json.loads(response.text)

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    required_inputs = ['age', 'gender', 'profession', 'interests', 'spending_behavior', 'shopping_style', 'preferred_platform']
    form_data = {field: request.form.get(field) for field in required_inputs}
    
    if not all(form_data.values()):
        return jsonify({"error": "All fields are required!"}), 400
        
    try:
        persona_intelligence = generate_customer_persona(form_data)
        return jsonify(persona_intelligence)
    except Exception as e:
        print("Backend Error Details:", str(e))
        return jsonify({"error": f"Failed to generate persona: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True)