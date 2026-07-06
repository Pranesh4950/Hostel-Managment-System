from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector
from datetime import datetime
from flask_mail import Mail, Message

app = Flask(__name__)
app.secret_key = 'your_secret_key'

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Thesql@93457",
    "database": "se"
}

app.config['MAIL_SERVER'] = 'smtp.gmail.com'  # Change this if needed
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'pranesh49500@gmail.com'  # Change this
app.config['MAIL_PASSWORD'] = 'aqqy gtse soji wloe '  # Change this
app.config['MAIL_DEFAULT_SENDER'] = 'pranesh49500@gmail.com'

mail = Mail(app)

# Connect to MySQL
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Thesql@93457",
    database="se"
)
cursor = db.cursor(dictionary=True)

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        wardenInt = request.form['wardenInt']
        wardenName = request.form['wardenName']
        mobile = request.form['mobile']
        email = request.form['email']
        password1 = request.form['password1']
        password2 = request.form['password2']

        if password1 != password2:
            return "Passwords do not match."

        cursor.execute("""
            INSERT INTO warden (wardenInt, wardenName, mobile, email, password1)
            VALUES (%s, %s, %s, %s, %s)
        """, (wardenInt, wardenName, mobile, email, password1))
        db.commit()
        return redirect(url_for('login'))

    return render_template('reg.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password1 = request.form['password1']

        cursor.execute("SELECT * FROM warden WHERE email = %s AND password1 = %s", (email, password1))
        account = cursor.fetchone()

        if account:
            session['email'] = email
            session['wardenName'] = account['wardenName']
            session['wardenInt'] = account['wardenInt']
            return redirect(url_for('home1'))
        else:
            return "Invalid credentials."

    return render_template('login1.html')

@app.route('/home1')
def home1():
    if 'email' not in session:
        return redirect(url_for('login'))
    return render_template('home1.html')

@app.route('/roomallocation')
def roomallocation():
    return render_template('roomallo.html')

@app.route('/chat1', methods=['GET', 'POST'])
def chat1():
    if 'wardenInt' in session:
        userId = session['wardenInt']
        userName = session.get('wardenName', 'Warden')
        isWarden = 1
        isStudent = 0
    elif 'studentInt' in session:
        userId = session['studentInt']
        userName = session.get('studentName', 'Student')
        isWarden = 0
        isStudent = 1
    else:
        return redirect('/login')

    if request.method == 'POST':
        message = request.form['message']
        cursor.execute("""
            INSERT INTO chat (userId, userName, student, warden, message)
            VALUES (%s, %s, %s, %s, %s)
        """, (userId, userName, isStudent, isWarden, message))
        db.commit()

    cursor.execute("SELECT * FROM chat ORDER BY dateTime ASC")
    messages = cursor.fetchall()

    return render_template('chat1.html', messages=messages, userId=userId)

@app.route('/view_requests')
def view_requests():
    if 'wardenInt' not in session:
        return redirect(url_for('login1'))

    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT stu_id FROM outpass_requests")
    requests = cursor.fetchall()
    conn.close()

    return render_template('view_requests.html', requests=requests)

@app.route('/request_details/<stu_id>')
def request_details(stu_id):
    if 'wardenInt' not in session:
        return redirect(url_for('login1'))

    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM outpass_requests WHERE stu_id = %s", (stu_id,))
    request_data = cursor.fetchone()
    conn.close()

    if not request_data:
        return "Request not found."

    return render_template('request_details.html', request_data=request_data)

@app.route('/grant_request/<stu_id>', methods=['POST'])
def grant_request(stu_id):
    if 'wardenInt' not in session:
        return redirect(url_for('login1'))

    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)

    # Fetch student request details before deleting
    cursor.execute("SELECT * FROM outpass_requests WHERE stu_id = %s", (stu_id,))
    request_data = cursor.fetchone()

    if request_data:
        # Prepare email content
        email = request_data['email']
        subject = "Outpass Granted"
        body = f"""
        Dear {request_data['name']},

        Your outpass request has been approved.

        Details:
        - In Date: {request_data['in_date']}
        - Out Date: {request_data['out_date']}
        - In Time: {request_data['in_time']}
        - Out Time: {request_data['out_time']}
        - Place: {request_data['place']}

        Please ensure compliance with hostel regulations.

        Regards,
        Hostel Administration
        """

        # Send email
        msg = Message(subject, recipients=[email], body=body)
        mail.send(msg)

        # Delete request from the database
        cursor.execute("DELETE FROM outpass_requests WHERE stu_id = %s", (stu_id,))
        conn.commit()

    conn.close()
    return redirect(url_for('view_requests'))

@app.route('/view_complaints')
def view_complaints():
    if 'wardenInt' not in session:
        return redirect(url_for('login1'))

    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM complaints")
    all_complaints = cursor.fetchall()
    conn.close()

    # Group complaints by category
    grouped = {}
    for complaint in all_complaints:
        cat = complaint['category']
        if cat not in grouped:
            grouped[cat] = []
        grouped[cat].append(complaint)

    return render_template("view_complaints.html", complaints=grouped)


@app.route('/delete_complaint/<int:complaint_id>', methods=['POST'])
def delete_complaint(complaint_id):
    if 'wardenInt' not in session:
        return redirect(url_for('login1'))

    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM complaints WHERE id = %s", (complaint_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('view_complaints'))








@app.route('/allocate_rooms')
def allocate_rooms():
    cursor.execute("SELECT reg_no, pre1, pre2, pre3 FROM roomAllocation")
    requests = cursor.fetchall()

    for req in requests:
        reg_no, pre1, pre2, pre3 = req['reg_no'], req['pre1'], req['pre2'], req['pre3']
        allocated = False

        for hostel_no in [pre1, pre2, pre3]:
            cursor.execute("SELECT roomNo, rem FROM hostelSize WHERE roomNo = %s AND rem > 0 LIMIT 1", (hostel_no,))
            room = cursor.fetchone()

            if room:
                room_no, rem = room['roomNo'], room['rem']

                cursor.execute("""
                    UPDATE students
                    SET room_no = %s, hostel_no = %s
                    WHERE reg_no = %s
                """, (room_no, hostel_no, reg_no))

                cursor.execute("""
                    UPDATE hostelSize
                    SET rem = rem - 1
                    WHERE roomNo = %s
                """, (room_no,))

                cursor.execute("""
                    DELETE FROM roomAllocation
                    WHERE reg_no = %s
                """, (reg_no,))

                db.commit()
                print(f"Room allocated to {reg_no} in Hostel {hostel_no}, Room {room_no}")
                allocated = True
                break

        if not allocated:
            print(f"No rooms available for {reg_no}")

    return "Room allocation process completed."

if __name__ == '__main__':
    app.run(debug=True)
