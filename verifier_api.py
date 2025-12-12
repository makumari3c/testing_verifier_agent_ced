from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Import the AI-powered verification from verifier.py
from verifier import verify_test_script

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configure upload folder
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    groq_api_key = os.getenv('GROQ_API_KEY')
    api_key_status = "configured" if groq_api_key else "missing"
    
    return jsonify({
        "status": "healthy",
        "service": "AI-Powered Test Verifier API",
        "version": "1.0.0",
        "groq_api_key": api_key_status
    })

@app.route('/verify', methods=['POST'])
def verify_endpoint():
    """
    Verify test script against natural language scenario via JSON payload
    Expected JSON format:
    {
        "steps": "Natural language description of test scenario or steps",
        "test_script": "playwright script content"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                "error": "No JSON data provided"
            }), 400
        
        steps = data.get('steps')
        test_script = data.get('test_script')
        
        if not steps:
            return jsonify({
                "error": "Missing 'steps' field in request"
            }), 400
        
        if not test_script:
            return jsonify({
                "error": "Missing 'test_script' field in request"
            }), 400
        
        try:
            result = verify_test_script(steps, test_script)
            return jsonify(result)
        except Exception as verification_error:
            # Handle LangChain parsing errors specifically
            error_msg = str(verification_error)
            if "OUTPUT_PARSING_FAILURE" in error_msg or "invalid JSON" in error_msg:
                return jsonify({
                    "error": "AI model returned invalid response format. Please try again.",
                    "details": "The verification model encountered a parsing error. This might be due to complex test steps or script content.",
                    "status": "error",
                    "suggestion": "Try simplifying the test steps or breaking them into smaller chunks."
                }), 500
            else:
                return jsonify({
                    "error": f"Verification failed: {error_msg}",
                    "status": "error"
                }), 500
        
    except Exception as e:
        return jsonify({
            "error": f"Internal server error: {str(e)}",
            "status": "error"
        }), 500

@app.route('/verify/file', methods=['POST'])
def verify_file_endpoint():
    """
    Verify test script against natural language scenario via file upload
    Expected form data:
    - steps_file: Text file containing natural language test scenario
    - script_file: Text file containing Playwright script
    """
    try:
        if 'steps_file' not in request.files:
            return jsonify({
                "error": "No steps file provided"
            }), 400
        
        if 'script_file' not in request.files:
            return jsonify({
                "error": "No script file provided"
            }), 400
        
        steps_file = request.files['steps_file']
        script_file = request.files['script_file']
        
        if steps_file.filename == '':
            return jsonify({
                "error": "No steps file selected"
            }), 400
        
        if script_file.filename == '':
            return jsonify({
                "error": "No script file selected"
            }), 400
        
        # Read file contents
        steps = steps_file.read().decode('utf-8')
        test_script = script_file.read().decode('utf-8')
        
        result = verify_test_script(steps, test_script)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            "error": f"Internal server error: {str(e)}"
        }), 500

@app.route('/verify/url', methods=['POST'])
def verify_url_endpoint():
    """
    Verify test script against steps via URL parameters
    Expected JSON format:
    {
        "steps_url": "http://example.com/steps.txt",
        "script_url": "http://example.com/script.js"
    }
    """
    try:
        import requests
        
        data = request.get_json()
        
        if not data:
            return jsonify({
                "error": "No JSON data provided"
            }), 400
        
        steps_url = data.get('steps_url')
        script_url = data.get('script_url')
        
        if not steps_url:
            return jsonify({
                "error": "Missing 'steps_url' field in request"
            }), 400
        
        if not script_url:
            return jsonify({
                "error": "Missing 'script_url' field in request"
            }), 400
        
        # Fetch content from URLs
        try:
            steps_response = requests.get(steps_url, timeout=10)
            steps_response.raise_for_status()
            steps = steps_response.text
            
            script_response = requests.get(script_url, timeout=10)
            script_response.raise_for_status()
            test_script = script_response.text
            
        except requests.RequestException as e:
            return jsonify({
                "error": f"Failed to fetch content from URLs: {str(e)}"
            }), 400
        
        result = verify_test_script(steps, test_script)
        return jsonify(result)
        
    except ImportError:
        return jsonify({
            "error": "requests library not available. Install with: pip install requests"
        }), 500
    except Exception as e:
        return jsonify({
            "error": f"Internal server error: {str(e)}"
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
