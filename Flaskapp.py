# ---------------- Imports ----------------
from flask import Flask, request, jsonify, session, send_file,render_template, url_for , redirect, flash
from tensorflow import keras
import numpy as np
import joblib
import json
import random
import os
import io
import pandas as pd
from nltk import WordNetLemmatizer, word_tokenize
from database import initDB, Chat, Prakriti   # ✅ DB Models
from question import questions   # <-- ✅ structured questions
from logger import logger
from utils import createPDF
import mysql.connector


# ---------------- Flask Setup ----------------
app = Flask(__name__)
app.secret_key = "supersecret"   # required for session state
db = initDB()  # ✅ Initialize DB session

# ---------------- Load Models ----------------
nlp_model = keras.models.load_model("Models/nlpbot.keras")        # Intent classifier
prakriti_model = keras.models.load_model("Models/prakriti.keras") # Prakriti prediction
words = joblib.load("Models/words")        # Vocabulary
classes = joblib.load("Models/classes")    # Intent classes
intents = json.loads(open("intents.json").read())  # Chatbot Q&A

lemmatizer = WordNetLemmatizer()

# ---------------- Load Diet Dataset ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # bot folder
DATA_PATH = os.path.join(BASE_DIR, "dataset", "diet.csv")

print("Loading diet.csv from:", DATA_PATH)  # debug
df = pd.read_csv(DATA_PATH)


def recommend_Diet(prakriti: str) -> list[str]:
    """Return diet recommendations for given prakriti"""
    try:
        recommends = (
            df.loc[df["Doshas"] == prakriti]
            .drop("Doshas", axis=1)
            .to_numpy()
            .tolist()[0]
        )
        recommends[0] = f"<b>To Consume : </b>{recommends[0]}"
        recommends[1] = f"<b>To Avoid : </b>{recommends[1]}"
        return recommends
    except IndexError:
        return [f"No diet recommendation found for {prakriti}."]


# ---------------- Routes ----------------
@app.route("/")
def home():
    session.clear()
    return render_template("index.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route('/take_appointment')
def take_appointment():
    return render_template('appointment.html')

@app.route("/admin", methods=["GET", "POST"])
def admin():
    conn = None
    cursor = None
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)

            # ✅ Only check credentials, don't insert
            cursor.execute(
                "SELECT * FROM admin WHERE username = %s AND password = %s",
                (username, password)
            )
            user = cursor.fetchone()

            if user:  # ✅ Found in DB → login success
                session["admin"] = username  # store in session
                flash("Login successful!", "success")
                return redirect(url_for("myappointments"))
            else:  # ❌ Wrong credentials
                flash("Invalid username or password!", "danger")

        except Exception as e:
            flash(f"Error: {str(e)}", "danger")

        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    return render_template("adminIndex.html")

@app.route('/myappointments')
def myappointments():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, name, email, phone, status FROM appointments")
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("MyAppointments.html", appointments=data)

# Mark as Completed
@app.route('/appointments/complete/<int:appt_id>')
def complete_appointment(appt_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE appointments SET status = %s WHERE id = %s", ("Completed", appt_id))
        conn.commit()
        flash("Appointment marked as completed!", "success")
    except Exception as e:
        print("Error:", e)
        flash("Failed to update appointment", "danger")
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('myappointments'))


# Delete Appointment
@app.route('/appointments/delete/<int:appt_id>')
def delete_appointment(appt_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM appointments WHERE id = %s", (appt_id,))
        conn.commit()
        flash("Appointment deleted successfully!", "success")
    except Exception as e:
        print("Error:", e)
        flash("Failed to delete appointment", "danger")
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('myappointments'))


# ==== Appointment Submission ====

@app.route('/submit_appointment', methods=['POST'])
def submit_appointment():
    name = request.form['name']
    email = request.form['email']
    phone = request.form['phone']
    gender = request.form['gender']
    blood_group = request.form['blood_group']
    prefer_date = request.form['prefer_date']
    prefer_time = request.form['prefer_time']
    consultation_mode = request.form['consultation_mode']

    conn = get_db_connection()
    cursor = conn.cursor()

    # Insert appointment without doctor_id
    cursor.execute("""
        INSERT INTO appointments 
        (name, email, phone, gender, blood_group, prefer_date, prefer_time, consultation_mode)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, (name, email, phone, gender, blood_group, prefer_date, prefer_time, consultation_mode))
    
    conn.commit()
    conn.close()

    # ✅ Removed email sending part

    flash("Appointment Requested Successfully", "success")
    return redirect(url_for('appointment_success'))

# ==== Success / Failure Pages ====
@app.route('/appointment_success')
def appointment_success():
    flash("Appointment successfully submitted!", "success")
    return render_template('appointment_success.html')

@app.route('/appointment_unsuccess')
def appointment_unsuccess():
    return render_template('appointment_unsuccess.html')

@app.route('/thank_you')
def thank_you():
    return render_template('thank_you.html')


# ==== Error Handlers ====
@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Not found"}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Internal server error"}), 500

# ==== DB Connection ====
def get_db_connection():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='',
        database='oldtable'
    )



# ---------------- NLP Helpers ----------------
def clean_up_sentence(sentence):
    """Tokenize and lemmatize"""
    sentence_words = word_tokenize(sentence)
    sentence_words = [lemmatizer.lemmatize(w.lower()) for w in sentence_words]
    return sentence_words


def bow(sentence, words):
    """Convert sentence into Bag of Words"""
    sentence_words = clean_up_sentence(sentence)
    bag = [0] * len(words)
    for s in sentence_words:
        for i, w in enumerate(words):
            if w == s:
                bag[i] = 1
    return np.array(bag)


def predict_intent(message):
    """Predict intent from message"""
    bag_vector = bow(message, words)
    res = nlp_model.predict(np.array([bag_vector]))[0]
    intent_index = np.argmax(res)
    return classes[intent_index], float(np.max(res))


# ---------------- Chat Endpoint ----------------
@app.route("/chat", methods=["POST"])
def chatbot():
    user_msg = request.json.get("message", "").strip()

    # Initialize session vars if first time
    if "flag" not in session:
        session["flag"] = 0   # 0 = normal chat, 1 = questionnaire
        session["answers"] = []
        session["q_index"] = 0

    # ---------------- Questionnaire Flow ----------------
    if session["flag"] == 1:
        # Map user's answer to option value (text)
        qdata = questions[session["q_index"]]
        options = qdata["options"]  # {"0": "Slim", "1": "Medium", "2": "Large"}

        # Match user message with option text
        ans_key = None
        for k, v in options.items():
            if user_msg.lower() == v.lower():
                ans_key = k
                break

        if ans_key is None:
            return jsonify({"response": "Please select a valid option using the buttons."})

        session["answers"].append(ans_key)
        session["q_index"] += 1

        # If more questions remain
        if session["q_index"] < len(questions):
            qdata = questions[session["q_index"]]
            q_text = qdata["question"]
            options = qdata["options"]
            buttons = [{"id": v, "label": v} for k, v in options.items()]  # send text labels

            # Include assets for ! icon
            assets = qdata.get("assets", {})
            has_assets = bool(assets.get("images") or assets.get("description"))

            return jsonify({
                "response": q_text,
                "buttons": buttons,
                "assets": assets if has_assets else None  # front-end can show ! icon
            })

        else:
            # Questionnaire completed → predict prakriti
            user_answers = np.array([list(map(int, session["answers"]))]).reshape(1, -1)
            prakriti_pred = prakriti_model.predict(user_answers)
            prakriti_type_idx = np.argmax(prakriti_pred)

            prakriti_labels = ["Vata", "Pitta", "Kapha",
                               "Vata+Pitta", "Vata+Kapha", "Pitta+Kapha"]
            prakriti_type = prakriti_labels[prakriti_type_idx]

            diet_recs = recommend_Diet(prakriti_type)
            diet_text = "<br>".join(diet_recs)

            # Save to DB
            try:
                new_record = Prakriti(prakriti_type=prakriti_type,
                                      answers=str(session["answers"]))
                db.add(new_record)
                db.commit()
            except Exception as e:
                db.rollback()
                logger.error(f"DB Error (Prakriti Save): {e}")

            # Reset flow
            session["flag"] = 0
            session["answers"] = []
            session["q_index"] = 0

            return jsonify({
                "response": f"✅ Your Prakriti type is <b>{prakriti_type}</b><br>{diet_text}"
            })

    # ---------------- NLP Intent Flow ----------------
    intent, confidence = predict_intent(user_msg)

    if intent == "prakriti":
        session["flag"] = 1
        session["answers"] = []
        session["q_index"] = 0

        qdata = questions[0]
        q_text = qdata["question"]
        options = qdata["options"]

        buttons = [{"id": v, "label": v} for k, v in options.items()]

        # Include assets for first question if available
        assets = qdata.get("assets", {})
        has_assets = bool(assets.get("images") or assets.get("description"))

        return jsonify({
            "response": f"Let’s begin! {q_text}",
            "buttons": buttons,
            "assets": assets if has_assets else None
        })

    else:
        # Search response from intents.json
        for intent_obj in intents["intents"]:
            if intent_obj["tag"] == intent:
                bot_reply = random.choice(intent_obj["responses"])

                # Save Chat to DB
                try:
                    chat_entry = Chat(user_message=user_msg, bot_reply=bot_reply)
                    db.add(chat_entry)
                    db.commit()
                except Exception as e:
                    db.rollback()
                    logger.error(f"DB Error (Chat Save): {e}")

                return jsonify({"response": bot_reply})

        return jsonify({"response": f"I didn’t understand. (Intent: {intent}, Confidence: {confidence:.2f})"})

# ---------------- PDF Generator ----------------
@app.route("/download_pdf", methods=["POST"])
def download_pdf():
    data = request.json  # expecting JSON payload

    consume = data.get("consume", "")
    avoid = data.get("avoid", "")
    dosha = data.get("dosha", "")
    lifeStyle = data.get("lifeStyle", "")

    if not (consume and avoid and dosha and lifeStyle):
        return jsonify({"error": "Missing required data"}), 400

    pdf_bytes = createPDF(consume, avoid, dosha, lifeStyle)

    return send_file(
        io.BytesIO(pdf_bytes),
        download_name=f"{dosha}_recommendation.pdf",
        mimetype="application/pdf"
    )


# ---------------- Run Flask ----------------
if __name__ == "__main__":
    app.run(debug=True)
