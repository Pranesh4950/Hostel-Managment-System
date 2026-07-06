from flask import Blueprint, render_template, request, redirect, session
from datetime import datetime
import mysql.connector

# Blueprint setup
inout_route = Blueprint('inout', __name__)

# Database connection function (included directly here)
def get_db():
    return mysql.connector.connect(
        host='localhost',
        user='root',       
        password='Thesql@93457',   
        database='se'     
    )

@inout_route.route('/', methods=['GET', 'POST'])
def inout():
    if 'user_id' not in session:
        return redirect('/login')

    db = get_db()
    regno = session['user_id']
    userName = session['user_name']
    status = ""

    if request.method == 'POST':
        cursor = db.cursor()
        cursor.execute("SELECT * FROM inoutStack WHERE regno = %s", (regno,))
        row = cursor.fetchone()

        now = datetime.now()

        if row:  # User is IN, now going OUT
            cursor.execute("DELETE FROM inoutStack WHERE regno = %s", (regno,))
            cursor.execute("""
                INSERT INTO inoutTimeHistory (reg_no, userName, Time, in_status, out_status)
                VALUES (%s, %s, %s, %s, %s)
            """, (regno, userName, now, 1, 0))
            status = "You are now marked as IN"
        else:  # User is OUT, now going IN
            cursor.execute("INSERT INTO inoutStack (regno) VALUES (%s)", (regno,))
            cursor.execute("""
                INSERT INTO inoutTimeHistory (reg_no, userName, Time, in_status, out_status)
                VALUES (%s, %s, %s, %s, %s)
            """, (regno, userName, now, 0, 1))
            status = "You are now marked as OUT"

        db.commit()
        cursor.close()
        db.close()

    return render_template('inout.html', status=status)
