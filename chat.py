from flask import Blueprint, render_template, request, session, redirect, jsonify
import mysql.connector
from datetime import datetime

chat_route = Blueprint("chat", __name__)

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Thesql@93457",
        database="se"
    )

@chat_route.route('/', methods=["GET"])
def chat():
    if "user_name" not in session:
        return redirect("/login")
    return render_template("chat.html")

@chat_route.route('/send', methods=["POST"])
def send_message():
    if "user_id" not in session or "user_name" not in session:
        return jsonify({"status": "unauthorized"}), 401

    message = request.form.get("message")
    if not message:
        return jsonify({"status": "empty"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO chat (userId, userName, student, warden, message, dateTime)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (
        session["user_id"],
        session["user_name"],
        1,  # assuming student
        0,
        message,
        datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    ))
    conn.commit()
    conn.close()
    return jsonify({"status": "success"}), 200

@chat_route.route('/messages', methods=["GET"])
def get_messages():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM chat ORDER BY id ASC")
    chats = cursor.fetchall()
    conn.close()
    return jsonify(chats)
