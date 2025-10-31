from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import json
import uuid
from datetime import datetime
import shutil
from werkzeug.utils import secure_filename
import requests
import msal

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
CANDIDATES_FOLDER = 'candidates'
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

# Create directories if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CANDIDATES_FOLDER, exist_ok=True)

# OneDrive Configuration (you'll need to set these up)
CLIENT_ID = os.getenv('ONEDRIVE_CLIENT_ID', '')
CLIENT_SECRET = os.getenv('ONEDRIVE_CLIENT_SECRET', '')
TENANT_ID = os.getenv('ONEDRIVE_TENANT_ID', '')
REDIRECT_URI = os.getenv('ONEDRIVE_REDIRECT_URI', 'http://localhost:5000/auth/callback')

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_onedrive_token():
    """Get OneDrive access token using MSAL"""
    try:
        authority = f"https://login.microsoftonline.com/{TENANT_ID}"
        app_msal = msal.ConfidentialClientApplication(
            CLIENT_ID,
            authority=authority,
            client_credential=CLIENT_SECRET,
        )
        
        # Try to get token from cache first
        accounts = app_msal.get_accounts()
        if accounts:
            result = app_msal.acquire_token_silent(
                scopes=["https://graph.microsoft.com/.default"],
                account=accounts[0]
            )
            if result and "access_token" in result:
                return result["access_token"]
        
        # If no cached token, get new one
        result = app_msal.acquire_token_for_client(
            scopes=["https://graph.microsoft.com/.default"]
        )
        
        if "access_token" in result:
            return result["access_token"]
        else:
            print(f"Error getting token: {result.get('error_description', 'Unknown error')}")
            return None
            
    except Exception as e:
        print(f"Error in get_onedrive_token: {str(e)}")
        return None

def upload_to_onedrive(file_path, file_name, folder_name="CandidateApplications"):
    """Upload file to OneDrive"""
    try:
        token = get_onedrive_token()
        if not token:
            return False, "Failed to get OneDrive token"
        
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/octet-stream'
        }
        
        # Create folder if it doesn't exist
        folder_url = f"https://graph.microsoft.com/v1.0/me/drive/root:/{folder_name}"
        folder_response = requests.get(folder_url, headers={'Authorization': f'Bearer {token}'})
        
        if folder_response.status_code == 404:
            # Create folder
            create_folder_url = "https://graph.microsoft.com/v1.0/me/drive/root/children"
            folder_data = {
                "name": folder_name,
                "folder": {},
                "@microsoft.graph.conflictBehavior": "rename"
            }
            requests.post(create_folder_url, 
                         headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'},
                         json=folder_data)
        
        # Upload file
        upload_url = f"https://graph.microsoft.com/v1.0/me/drive/root:/{folder_name}/{file_name}:/content"
        
        with open(file_path, 'rb') as file:
            response = requests.put(upload_url, headers=headers, data=file)
        
        if response.status_code in [200, 201]:
            return True, "File uploaded successfully"
        else:
            return False, f"Upload failed: {response.text}"
            
    except Exception as e:
        return False, f"Error uploading to OneDrive: {str(e)}"

def save_candidate_data(data, folder_name="CandidateApplications"):
    """Save candidate data as JSON to OneDrive"""
    try:
        # Save locally first
        filename = f"application_{data['firstName']}_{data['lastName']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        local_path = os.path.join(CANDIDATES_FOLDER, filename)
        
        with open(local_path, 'w') as f:
            json.dump(data, f, indent=2)
        
        # Upload to OneDrive
        success, message = upload_to_onedrive(local_path, filename, folder_name)
        
        if success:
            # Clean up local file after successful upload
            os.remove(local_path)
            return True, "Data saved to OneDrive successfully"
        else:
            return False, f"Failed to upload data: {message}"
            
    except Exception as e:
        return False, f"Error saving candidate data: {str(e)}"

@app.route('/')
def serve_index():
    return send_from_directory('..', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('..', filename)

@app.route('/api/submit-application', methods=['POST'])
def submit_application():
    try:
        # Get form data
        data = {
            'firstName': request.form.get('firstName'),
            'lastName': request.form.get('lastName'),
            'email': request.form.get('email'),
            'phone': request.form.get('phone'),
            'position': request.form.get('position'),
            'experience': request.form.get('experience'),
            'skills': request.form.get('skills'),
            'coverLetter': request.form.get('coverLetter'),
            'submissionDate': request.form.get('submissionDate'),
            'submissionTime': request.form.get('submissionTime'),
            'applicationId': str(uuid.uuid4())
        }
        
        # Validate required fields
        required_fields = ['firstName', 'lastName', 'email', 'phone', 'position', 'experience', 'skills']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'success': False, 'message': f'{field} is required'}), 400
        
        # Handle file upload
        resume_filename = None
        if 'resume' in request.files:
            file = request.files['resume']
            if file and file.filename != '':
                if allowed_file(file.filename):
                    # Check file size
                    file.seek(0, os.SEEK_END)
                    file_size = file.tell()
                    file.seek(0)
                    
                    if file_size > MAX_FILE_SIZE:
                        return jsonify({'success': False, 'message': 'File size exceeds 5MB limit'}), 400
                    
                    # Save file
                    filename = secure_filename(f"{data['applicationId']}_{file.filename}")
                    file_path = os.path.join(UPLOAD_FOLDER, filename)
                    file.save(file_path)
                    
                    # Upload to OneDrive
                    success, message = upload_to_onedrive(file_path, filename, "CandidateResumes")
                    if success:
                        resume_filename = filename
                        # Clean up local file
                        os.remove(file_path)
                    else:
                        return jsonify({'success': False, 'message': f'Failed to upload resume: {message}'}), 500
                else:
                    return jsonify({'success': False, 'message': 'Invalid file type. Please upload PDF, DOC, or DOCX'}), 400
        
        # Add resume filename to data
        data['resumeFilename'] = resume_filename
        
        # Save candidate data to OneDrive
        success, message = save_candidate_data(data)
        if not success:
            return jsonify({'success': False, 'message': message}), 500
        
        return jsonify({
            'success': True, 
            'message': 'Application submitted successfully',
            'applicationId': data['applicationId']
        })
        
    except Exception as e:
        print(f"Error in submit_application: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

@app.route('/api/onedrive-status', methods=['GET'])
def onedrive_status():
    """Check OneDrive connection status"""
    token = get_onedrive_token()
    if token:
        return jsonify({'connected': True, 'message': 'OneDrive connected successfully'})
    else:
        return jsonify({'connected': False, 'message': 'OneDrive not connected'})

if __name__ == '__main__':
    print("Starting Deltacubes Career Portal Server...")
    print("OneDrive integration:", "Enabled" if CLIENT_ID else "Disabled (set environment variables)")
    print("Server running at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
