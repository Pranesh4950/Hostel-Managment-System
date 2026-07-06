import os
import json
import cv2
import numpy as np
import mysql.connector
from flask import Flask, render_template, request
from deepface import DeepFace

app = Flask(__name__)

UPLOAD_FOLDER = "static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Database Connection Function
def db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Thesql@93457",
        database="se"
    )

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/save_data", methods=["POST"])
def save_data():
    try:
        reg_no = request.form["reg_no"]
        digital_no = request.form["digital_no"]
        name = request.form["name"]
        year = request.form["year"]
        room_no = request.form["room_no"]
        hostel_no = request.form["hostel_no"]
        gender = request.form["gender"]

        if "photo" not in request.files:
            return "❌ No photo uploaded", 400

        image_file = request.files["photo"]
        if image_file.filename == "":
            return "❌ No file selected", 400

        # Save Image
        image_path = os.path.join(app.config["UPLOAD_FOLDER"], image_file.filename)
        image_file.save(image_path)

        # Resize for better detection
        img = cv2.imread(image_path)
        resized_img = cv2.resize(img, (160, 160))
        cv2.imwrite(image_path, resized_img)

        # Get Embedding
        embedding = DeepFace.represent(image_path, model_name="Facenet", enforce_detection=False)[0]['embedding']
        embedding_json = json.dumps(embedding)

        # Insert into Database
        conn = db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO students (reg_no, digital_no, name, year, room_no, hostel_no, gender, photo_path, embedding)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (reg_no, digital_no, name, year, room_no, hostel_no, gender, image_path, embedding_json))
        conn.commit()
        conn.close()

        return render_template("success.html", name=name)

    except Exception as e:
        return f"❌ Error: {str(e)}", 500

if __name__ == "__main__":
    app.run(port=5000)
