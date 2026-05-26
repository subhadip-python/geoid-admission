from flask import Flask, render_template, request, redirect, send_file, url_for
import sqlite3
import smtplib
import os

from email.message import EmailMessage
from reportlab.pdfgen import canvas

app = Flask(__name__)

# ======================================
# DATABASE CREATE
# ======================================

def init_db():

    conn = sqlite3.connect("admissions.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS admissions(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        student_name TEXT,
        guardian_name TEXT,
        contact TEXT,
        email TEXT,
        dob TEXT,
        course TEXT,
        address TEXT

    )
    """)

    conn.commit()
    conn.close()

init_db()

# ======================================
# EMAIL FUNCTION
# ======================================

def send_email(receiver_email, student_name, course):

    # YOUR GMAIL
    sender_email = "geoidstudycentre@gmail.com"

    # GOOGLE APP PASSWORD
    # Example:
    # sender_password = "abcd efgh ijkl mnop"

    sender_password = "YOUR_APP_PASSWORD"

    msg = EmailMessage()

    msg["Subject"] = "Admission Confirmation - GEOID STUDY CENTRE"
    msg["From"] = sender_email
    msg["To"] = receiver_email

    msg.set_content(f"""
Hello {student_name},

Congratulations!

Your admission application has been submitted successfully.

Selected Course:
{course}

Thank you for choosing GEOID STUDY CENTRE.

Regards,
GEOID STUDY CENTRE
""")

    try:

        with smtplib.SMTP_SSL(
            "smtp.gmail.com",
            465
        ) as smtp:

            smtp.login(
                sender_email,
                sender_password
            )

            smtp.send_message(msg)

        print("Email Sent Successfully")

    except Exception as e:

        print("Email Error:", e)

# ======================================
# PDF GENERATOR
# ======================================

def generate_pdf(

    student_name,
    guardian_name,
    contact,
    course

):

    # CREATE FOLDER

    folder = "pdf_slips"

    if not os.path.exists(folder):

        os.makedirs(folder)

    # FILE NAME

    filename = f"{student_name}_admission_slip.pdf"

    filepath = os.path.join(
        folder,
        filename
    )

    # CREATE PDF

    pdf = canvas.Canvas(filepath)

    # HEADER

    pdf.setFont(
        "Helvetica-Bold",
        24
    )

    pdf.drawString(
        120,
        800,
        "GEOID STUDY CENTRE"
    )

    # BODY

    pdf.setFont(
        "Helvetica",
        14
    )

    pdf.drawString(
        100,
        740,
        f"Student Name : {student_name}"
    )

    pdf.drawString(
        100,
        710,
        f"Guardian Name : {guardian_name}"
    )

    pdf.drawString(
        100,
        680,
        f"Contact Number : {contact}"
    )

    pdf.drawString(
        100,
        650,
        f"Selected Course : {course}"
    )

    pdf.setFont(
        "Helvetica-Bold",
        16
    )

    pdf.drawString(
        100,
        590,
        "Admission Status : SUCCESS"
    )

    pdf.setFont(
        "Helvetica",
        12
    )

    pdf.drawString(
        100,
        540,
        "Thank you for applying at GEOID STUDY CENTRE."
    )

    pdf.drawString(
        100,
        515,
        "Please keep this admission slip safe."
    )

    pdf.save()

    return filename

# ======================================
# HOME PAGE
# ======================================

@app.route("/")
def home():

    return render_template("index.html")

# ======================================
# SUCCESS PAGE
# ======================================

@app.route("/success")
def success():

    pdf_file = request.args.get("file")

    return render_template(

        "success.html",
        pdf_file=pdf_file

    )

# ======================================
# DOWNLOAD PDF
# ======================================

@app.route("/download/<filename>")
def download(filename):

    filepath = os.path.join(
        "pdf_slips",
        filename
    )

    return send_file(

        filepath,
        as_attachment=True

    )

# ======================================
# ADMIN PANEL
# ======================================

@app.route("/admin")
def admin():

    conn = sqlite3.connect("admissions.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM admissions"
    )

    data = cursor.fetchall()

    conn.close()

    return render_template(

        "admin.html",
        data=data

    )

# ======================================
# FORM SUBMIT
# ======================================

@app.route("/submit", methods=["POST"])
def submit():

    # GET FORM DATA

    student_name = request.form["student_name"]
    guardian_name = request.form["guardian_name"]
    contact = request.form["contact"]
    email = request.form["email"]
    dob = request.form["dob"]
    course = request.form["course"]
    address = request.form["address"]

    # SAVE TO DATABASE

    conn = sqlite3.connect("admissions.db")
    cursor = conn.cursor()

    cursor.execute("""

    INSERT INTO admissions

    (

        student_name,
        guardian_name,
        contact,
        email,
        dob,
        course,
        address

    )

    VALUES (?, ?, ?, ?, ?, ?, ?)

    """, (

        student_name,
        guardian_name,
        contact,
        email,
        dob,
        course,
        address

    ))

    conn.commit()
    conn.close()

    # SEND EMAIL

    if email != "":

        send_email(

            email,
            student_name,
            course

        )

    # GENERATE PDF

    pdf_file = generate_pdf(

        student_name,
        guardian_name,
        contact,
        course

    )

    # REDIRECT SUCCESS PAGE

    return redirect(

        url_for(
            "success",
            file=pdf_file
        )

    )

# ======================================
# RUN SERVER
# ======================================

if __name__ == "__main__":

    app.run(debug=True)