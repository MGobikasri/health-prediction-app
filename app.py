import streamlit as st
import sqlite3
import pandas as pd
import re

# ------------------ PAGE CONFIG ------------------
st.set_page_config(page_title="Health App", layout="wide")

# ------------------ CUSTOM CSS ------------------
st.markdown("""
    <style>
    body {
        background-color: #f0f8ff;
    }
    .stApp {
        background: linear-gradient(to right, #dfe9f3, #ffffff);
    }
    h1 {
        color: #2c3e50;
        text-align: center;
    }
    .stButton>button {
        background-color: #4CAF50;
        color: white;
        border-radius: 10px;
        height: 3em;
        width: 100%;
    }
    .stTextInput, .stNumberInput {
        border-radius: 10px;
    }
    </style>
""", unsafe_allow_html=True)

# ------------------ DATABASE ------------------
conn = sqlite3.connect("health.db", check_same_thread=False)
c = conn.cursor()

c.execute('''
CREATE TABLE IF NOT EXISTS patients (
    name TEXT,
    dob TEXT,
    email TEXT,
    glucose REAL,
    haemoglobin REAL,
    cholesterol REAL,
    remarks TEXT
)
''')

# ------------------ PREDICTION ------------------
def predict(glucose, haemoglobin, cholesterol):
    if glucose > 140 or cholesterol > 240:
        return "🔴 High Risk - Consult Doctor"
    elif haemoglobin < 12:
        return "🟡 Possible Anemia"
    else:
        return "🟢 Normal"

# ------------------ VALIDATION ------------------
def valid_email(email):
    pattern = r"[^@]+@[^@]+\.[^@]+"
    return re.match(pattern, email)

# ------------------ TITLE ------------------
st.title("🩺 Health Prediction Dashboard")

# ------------------ MENU ------------------
menu = ["➕ Add", "📋 View", "✏️ Update", "❌ Delete"]
choice = st.sidebar.selectbox("Navigation", menu)

# ------------------ ADD ------------------
if choice == "➕ Add":
    st.subheader("Add Patient Details")

    col1, col2 = st.columns(2)

    with col1:
        name = st.text_input("Full Name")
        dob = st.date_input("Date of Birth")
        email = st.text_input("Email")

    with col2:
        glucose = st.number_input("Glucose", min_value=0.0)
        haemoglobin = st.number_input("Haemoglobin", min_value=0.0)
        cholesterol = st.number_input("Cholesterol", min_value=0.0)

    if st.button("Submit"):
        if not name:
            st.error("Name is required")
        elif not valid_email(email):
            st.error("Invalid email format")
        else:
            remarks = predict(glucose, haemoglobin, cholesterol)

            c.execute("INSERT INTO patients VALUES (?,?,?,?,?,?,?)",
                      (name, str(dob), email, glucose, haemoglobin, cholesterol, remarks))
            conn.commit()

            st.success("✅ Patient Added Successfully")
            st.info(f"Prediction Result: {remarks}")

# ------------------ VIEW ------------------
elif choice == "📋 View":
    st.subheader("Patient Records")

    df = pd.read_sql_query("SELECT * FROM patients", conn)
    st.dataframe(df, use_container_width=True)

# ------------------ UPDATE ------------------
elif choice == "✏️ Update":
    st.subheader("Update Patient")

    df = pd.read_sql_query("SELECT * FROM patients", conn)
    st.dataframe(df, use_container_width=True)

    name = st.text_input("Enter Name to Update")

    col1, col2, col3 = st.columns(3)
    with col1:
        new_glucose = st.number_input("New Glucose", min_value=0.0)
    with col2:
        new_haemoglobin = st.number_input("New Haemoglobin", min_value=0.0)
    with col3:
        new_cholesterol = st.number_input("New Cholesterol", min_value=0.0)

    if st.button("Update"):
        remarks = predict(new_glucose, new_haemoglobin, new_cholesterol)

        c.execute("""
        UPDATE patients 
        SET glucose=?, haemoglobin=?, cholesterol=?, remarks=?
        WHERE name=?
        """, (new_glucose, new_haemoglobin, new_cholesterol, remarks, name))

        conn.commit()
        st.success("✅ Updated Successfully")

# ------------------ DELETE ------------------
elif choice == "❌ Delete":
    st.subheader("Delete Patient")

    name = st.text_input("Enter Name to Delete")

    if st.button("Delete"):
        c.execute("DELETE FROM patients WHERE name=?", (name,))
        conn.commit()

        st.success("🗑️ Deleted Successfully")