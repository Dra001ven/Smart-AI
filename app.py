import os
import json
from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
from google import genai
from google.genai import types

app = Flask(__name__)

# --- CONFIGURATION ---
client = genai.Client(api_key=os.environ.get("AIzaSyAE82dAfOKKpLHNy8epIvQs4kxQAv7WsMo"))

UPLOAD_FOLDER = 'temp_uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 250 * 1024 * 1024  

def generate_questions_from_pdfs(pdf_paths):
    """Uploads multiple PDFs to Gemini and extracts 60 CBT questions."""
    uploaded_gemini_files = []
    
    try:
        print(f"Uploading {len(pdf_paths)} file(s) to Gemini...")
        
        # 1. Upload ALL files to Gemini
        for path in pdf_paths:
            gemini_file = client.files.upload(file=path)
            uploaded_gemini_files.append(gemini_file)
        
        prompt = """
        Read the attached study materials. Generate exactly 60 high-quality, multiple-choice 
        questions based ONLY on the combined content of these documents. 
        
        You MUST return the result as a raw JSON array. Do not include markdown formatting like ```json.
        
        Format requirement:
        [
            {
                "id": 1,
                "question": "The question text here?",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "answer": 0,  
                "topic": "General Theme of the Question" 
            }
        ]
        """
        
        print("Analyzing documents and generating questions...")
        
        # 2. Combine all the uploaded files and the prompt into one list
        contents_to_send = uploaded_gemini_files + [prompt]
        
        # 3. Ask Gemini to generate the content based on everything
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=contents_to_send,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        
        # 4. Clean up files from Google's servers
        for g_file in uploaded_gemini_files:
            client.files.delete(name=g_file.name)
            
        exam_data = json.loads(response.text)
        return exam_data

    except Exception as e:
        print(f"AI Generation Error: {e}")
        # Ensure cleanup happens even if it fails
        for g_file in uploaded_gemini_files:
            client.files.delete(name=g_file.name)
        return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload-and-generate', methods=['POST'])
def upload_and_generate():
    # Notice we use getlist() now to grab multiple files sent from the frontend
    files = request.files.getlist('pdf_documents')
    
    if not files or files[0].filename == '':
        return jsonify({"error": "No files uploaded"}), 400

    saved_filepaths = []
    
    # Save all files locally first
    for file in files:
        if file:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            saved_filepaths.append(filepath)
            
    # Send the list of file paths to the AI function
    generated_exam = generate_questions_from_pdfs(saved_filepaths)
    
    # Delete all the temporary local files to save space
    for filepath in saved_filepaths:
        os.remove(filepath)
        
    if generated_exam:
        return jsonify({"message": "Success", "exam": generated_exam}), 200
    else:
        return jsonify({"error": "Failed to generate questions. Check your terminal for errors."}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)