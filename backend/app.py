from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from ser import analyze_audio

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'audio' not in request.files:
        return jsonify({'error': 'no audio uploaded'}), 400

    file = request.files['audio']
    filename = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filename)

    try:
        result = analyze_audio(filename)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)





#cd backend 
#venv\Scripts\Activate.ps1
#python app.py


#cd frontend
#npm run dev