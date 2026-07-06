import os
import json
import numpy as np
import mysql.connector
from flask import Flask, request, render_template, redirect, url_for, session
from deepface import DeepFace

# Import Blueprints
from home import home_route
from profile import profile_route
from reqallo import reqallo_route
from attendance import attendance_route  # ✅ Fixed import
from chat import chat_route
from inout import inout_route
from complaint import complaint_route
from chatbot import chatbot_bp
from outpass import outpass_bp  # ✅ Add this

app = Flask(__name__)
app.secret_key = "your_secret_key"  # For session management

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Register Blueprints
app.register_blueprint(home_route, url_prefix="/home")
app.register_blueprint(profile_route, url_prefix="/profile")
app.register_blueprint(reqallo_route, url_prefix="/reqallo")
app.register_blueprint(attendance_route, url_prefix="/attendance")  # ✅ Fixed
app.register_blueprint(chat_route, url_prefix="/chat")
app.register_blueprint(inout_route, url_prefix="/inout")
app.register_blueprint(complaint_route, url_prefix="/complaint")
app.register_blueprint(chatbot_bp, url_prefix='/chatbot')
app.register_blueprint(outpass_bp, url_prefix="/outpass")  # ✅ Add this too

# Database Connection
def db_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Thesql@93457",
            database="se"
        )
        return conn
    except Exception as e:
        print(f"Database Connection Error: {e}")
        return None

def get_face_embedding(image_path):
    try:
        return np.array(DeepFace.represent(image_path, model_name="Facenet")[0]['embedding'])
    except Exception as e:
        print(f"Error generating embedding: {e}")
        return None

def store_user_details(reg_no, name, image_path, embedding):
    conn = db_connection()
    if conn is None:
        return "❌ Database connection failed", 500

    cursor = conn.cursor()
    embedding_json = json.dumps(embedding.tolist())

    cursor.execute("""
        INSERT INTO students (reg_no, name, photo_path, embedding) 
        VALUES (%s, %s, %s, %s)
    """, (reg_no, name, image_path, embedding_json))

    conn.commit()
    conn.close()

def get_existing_embeddings():
    conn = db_connection()
    if conn is None:
        return {}, {}

    cursor = conn.cursor()
    cursor.execute("SELECT reg_no, name, embedding FROM students")
    results = cursor.fetchall()
    conn.close()

    embeddings = {}
    names = {}
    for reg_no, name, embedding_json in results:
        embeddings[reg_no] = np.array(json.loads(embedding_json))
        names[reg_no] = name
    return embeddings, names

def cosine_similarity(v1, v2):
    return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))

def get_user_details(reg_no):
    conn = db_connection()
    if conn is None:
        return None

    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT reg_no, digital_no, name, year, room_no, hostel_no, gender 
        FROM students WHERE reg_no = %s
    """, (reg_no,))
    
    user_data = cursor.fetchone()
    conn.close()
    return user_data

def check_face_login(image_path, threshold=0.6):
    input_embedding = get_face_embedding(image_path)
    if input_embedding is None:
        return None, None

    existing_embeddings, names = get_existing_embeddings()
    for reg_no, embedding in existing_embeddings.items():
        similarity = cosine_similarity(input_embedding, embedding)
        if similarity > threshold:
            return reg_no, names[reg_no]

    return None, None

# Routes
@app.route('/')
def register_page():
    return render_template('index.html')

@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/save_data', methods=['POST'])
def save_data():
    reg_no = request.form.get("reg_no")
    name = request.form.get("name")
    
    if not all([reg_no, name]):
        return "❌ Missing registration details.", 400

    if "photo" not in request.files:
        return "❌ No photo uploaded", 400

    file = request.files["photo"]
    if file.filename == "":
        return "❌ No selected file", 400

    image_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(image_path)

    embedding = get_face_embedding(image_path)
    if embedding is None:
        return "❌ Face embedding could not be generated.", 500

    store_user_details(reg_no, name, image_path, embedding)
    return "✅ Registration successful!", 200

@app.route('/login', methods=['POST'])
def login():
    if "photo" not in request.files:
        return "❌ No file uploaded", 400

    file = request.files["photo"]
    if file.filename == "":
        return "❌ No selected file", 400

    image_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(image_path)

    user_id, user_name = check_face_login(image_path)
    if user_id:
        session["user_id"] = user_id  
        session["user_name"] = user_name  

        user_data = get_user_details(user_id)
        if user_data:
            session["user_data"] = user_data
        
        return redirect(url_for("home.home"))
    else:
        return "❌ Login failed. Face not recognized.", 401

@app.route("/logout")
def logout():
    session.pop("user_id", None)
    session.pop("user_name", None)
    return redirect(url_for("register_page"))

if __name__ == "__main__":
    app.run(debug=True, port=5001)
