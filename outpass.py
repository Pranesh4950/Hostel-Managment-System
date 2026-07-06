from flask import Blueprint, render_template, request, redirect, url_for, session
import mysql.connector

outpass_bp = Blueprint('outpass', __name__)

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Thesql@93457",
    "database": "se"
}

@outpass_bp.route('/')
def outpass():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))  # or your custom login route
    return render_template('outpass.html', stu_id=session['user_id'])

@outpass_bp.route('/submit', methods=['POST'])
def submit_outpass():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))

    stu_id = session['user_id']
    name = request.form['name']
    in_date = request.form['in_date']
    out_date = request.form['out_date']
    in_time = request.form['in_time']
    out_time = request.form['out_time']
    place = request.form['place']
    stu_mobile = request.form['stu_mobile']
    parent_mobile = request.form['parent_mobile']
    email = request.form['email']

    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM outpass_requests WHERE stu_id = %s", (stu_id,))
    existing_request = cursor.fetchone()

    if existing_request:
        conn.close()
        return f"❌ Request already submitted for {stu_id}."

    cursor.execute('''
        INSERT INTO outpass_requests 
        (stu_id, name, in_date, out_date, in_time, out_time, place, stu_mobile, parent_mobile, email)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    ''', (stu_id, name, in_date, out_date, in_time, out_time, place, stu_mobile, parent_mobile, email))

    conn.commit()
    conn.close()

    return f"✅ Outpass Request Submitted Successfully for {stu_id}!"
