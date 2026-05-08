from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)


def init_db():

    conn = sqlite3.connect('complaints.db')
    c = conn.cursor()

    c.execute('''
    CREATE TABLE IF NOT EXISTS complaints (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        complaint TEXT,
        category TEXT,
        priority TEXT,
        department TEXT,
        status TEXT,
        date TEXT
    )
    ''')

    conn.commit()
    conn.close()

init_db()



def categorize(text):

    text = text.lower()

    if any(word in text for word in ["garbage", "waste", "dustbin", "trash", "dirty"]):
        return ("Cleanliness Issue", "Municipal Department", "Medium")

    elif any(word in text for word in ["water", "leak", "pipe", "drain", "sewage"]):
        return ("Water & Drainage Issue", "Water Department", "High")

    elif any(word in text for word in ["light", "electric", "power", "streetlight", "voltage"]):
        return ("Electricity Issue", "Electricity Department", "High")

    elif any(word in text for word in ["road", "pothole", "traffic", "bridge", "street"]):
        return ("Road & Traffic Issue", "Road Transport Department", "High")

    elif any(word in text for word in ["hospital", "doctor", "health", "ambulance", "medicine"]):
        return ("Health Care Issue", "Health Department", "Critical")

    elif any(word in text for word in ["internet", "wifi", "network", "signal", "broadband"]):
        return ("Internet & Network Issue", "Telecom Department", "Medium")

    elif any(word in text for word in ["bank", "atm", "loan", "upi", "transaction", "account"]):
        return ("Banking Complaint", "Banking Department", "Critical")

    elif any(word in text for word in ["cyber", "hacking", "otp", "phishing", "scam"]):
        return ("Cyber Crime Complaint", "Cyber Crime Department", "Critical")

    elif any(word in text for word in ["crime", "fight", "violence", "robbery", "theft"]):
        return ("Police Complaint", "Police Department", "Critical")

    elif any(word in text for word in ["school", "college", "teacher", "exam", "university"]):
        return ("Education Complaint", "Education Department", "Medium")

    elif any(word in text for word in ["train", "railway", "station", "ticket"]):
        return ("Railway Complaint", "Railway Department", "Medium")

    elif any(word in text for word in ["bus", "metro", "taxi", "auto", "transport"]):
        return ("Transport Complaint", "Transport Department", "Medium")

    elif any(word in text for word in ["government", "corruption", "ration", "document", "officer"]):
        return ("Government Service Complaint", "Government Department", "High")

    elif any(word in text for word in ["fire", "smoke", "burning"]):
        return ("Fire Emergency Complaint", "Fire Department", "Critical")

    elif any(word in text for word in ["pollution", "tree", "environment", "air"]):
        return ("Environmental Complaint", "Environment Department", "Medium")

    elif any(word in text for word in ["dog", "cow", "animal", "stray"]):
        return ("Animal Control Complaint", "Animal Control Department", "Low")

    elif any(word in text for word in ["noise", "loud", "speaker", "sound"]):
        return ("Noise Pollution Complaint", "Police Department", "Low")

    elif any(word in text for word in ["house", "building", "flat", "rent"]):
        return ("Housing Complaint", "Housing Department", "Medium")

    elif any(word in text for word in ["job", "salary", "employee", "company"]):
        return ("Employment Complaint", "Labor Department", "Medium")

    else:
        return ("Other Public Complaint", "General Department", "Low")




@app.route('/', methods=['GET', 'POST'])
def home():

    conn = sqlite3.connect('complaints.db')
    c = conn.cursor()

    if request.method == 'POST':

        name = request.form.get('name')
        complaint = request.form.get('complaint')

        category, department, priority = categorize(complaint)

        current_date = datetime.now().strftime("%d-%m-%Y %H:%M")

        c.execute("""
        INSERT INTO complaints
        (name, complaint, category, priority, department, status, date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            name,
            complaint,
            category,
            priority,
            department,
            "Pending",
            current_date
        ))

        conn.commit()

    c.execute("SELECT * FROM complaints ORDER BY id DESC")
    data = c.fetchall()

    conn.close()

    return render_template('index.html', complaints=data)




@app.route('/resolve/<int:id>')
def resolve(id):

    conn = sqlite3.connect('complaints.db')
    c = conn.cursor()

    c.execute("""
    UPDATE complaints
    SET status='Resolved'
    WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect('/')




@app.route('/delete/<int:id>')
def delete(id):

    conn = sqlite3.connect('complaints.db')
    c = conn.cursor()

    c.execute("""
    DELETE FROM complaints
    WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect('/')




@app.route('/search', methods=['POST'])
def search():

    keyword = request.form.get('keyword', '')

    conn = sqlite3.connect('complaints.db')
    c = conn.cursor()

    c.execute("""
    SELECT * FROM complaints
    WHERE complaint LIKE ?
    OR category LIKE ?
    OR department LIKE ?
    """, (
        '%' + keyword + '%',
        '%' + keyword + '%',
        '%' + keyword + '%'
    ))

    data = c.fetchall()

    conn.close()

    return render_template('index.html', complaints=data)




if __name__ == '__main__':
    app.run(debug=True)