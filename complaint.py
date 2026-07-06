from flask import Blueprint, render_template, request, redirect, url_for, session
import mysql.connector
import joblib
from datetime import datetime

complaint_route = Blueprint("complaint", __name__)

classifier_model = joblib.load('ml_model/complaint_classifier.pkl')

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Thesql@93457",
    "database": "se"
}

@complaint_route.route('/', methods=['GET', 'POST'])
def complaint():
    if 'user_name' not in session:
        return redirect(url_for('/login'))
    #return render_template("chat.html")

    prediction = None
    if request.method == 'POST':
        complaint_text = request.form['complaint_text']
        name = request.form['name']
        room_no = request.form['room_no']
        stu_id = session['user_id']

        predicted_category = str(classifier_model.predict([complaint_text])[0])

        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO complaints (stu_id, name, room_no, complaint_text, category)
            VALUES (%s, %s, %s, %s, %s)
        ''', (stu_id, name, room_no, complaint_text, predicted_category))
        conn.commit()
        conn.close()

        prediction = predicted_category

    return render_template('complaint.html', prediction=prediction)