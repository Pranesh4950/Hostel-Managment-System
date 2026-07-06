import os
import json
import numpy as np
import mysql.connector
from flask import Flask, request, render_template, redirect, url_for
from deepface import DeepFace

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Database Connection
def db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Thesql@93457",
        database="se"
    )

def get_face_embedding(image_path):
    try:
        return np.array(DeepFace.represent(image_path, model_name="Facenet")[0]['embedding'])
    except Exception as e:
        print(f"Error generating embedding: {e}")
        return None

def get_existing_embeddings():
    conn = db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT reg_no, embedding FROM students")
    results = cursor.fetchall()
    conn.close()

    embeddings = {}
    for reg_no, embedding_json in results:
        embeddings[reg_no] = np.array(json.loads(embedding_json))
    return embeddings

def cosine_similarity(v1, v2):
    return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))

def check_face_login(image_path, threshold=0.6):
    input_embedding = get_face_embedding(image_path)
    if input_embedding is None:
        return None
    
    existing_embeddings = get_existing_embeddings()
    for reg_no, embedding in existing_embeddings.items():
        similarity = cosine_similarity(input_embedding, embedding)
        if similarity > threshold:
            return reg_no
    
    return None

@app.route("/")
def index():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    if "photo" not in request.files:
        return "❌ No file uploaded", 400

    file = request.files["photo"]
    if file.filename == "":
        return "❌ No selected file", 400

    image_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(image_path)

    user = check_face_login(image_path)
    if user:
        return redirect(url_for("home"))
    else:
        return "❌ Login failed. Face not recognized.", 401

@app.route("/home")
def home():
    return render_template("home.html")

if __name__ == "__main__":
    app.run(port=5001)
