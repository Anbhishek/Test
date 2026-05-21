import streamlit as st
import requests

# Backend API URL
API_URL = "http://127.0.0.1:8000/generate-and-send/"

st.set_page_config(page_title="AI Email Agent", layout="centered")

st.title("📧 AI Email Automation Agent")

st.write("Generate and send emails using AI + RAG")

# Input fields
sender_name = st.text_input("Sender Name")
recipient_email = st.text_input("Recipient Email")
purpose = st.text_area("Purpose of Email")

tone = st.selectbox(
    "Select Tone",
    ["professional", "friendly", "formal", "persuasive"]
)

# Button
if st.button("🚀 Generate & Send Email"):
    if not sender_name or not recipient_email or not purpose:
        st.warning("Please fill all fields")
    else:
        payload = {
            "sender_name": sender_name,
            "recipient_email": recipient_email,
            "purpose": purpose,
            "tone": tone
        }

        try:
            response = requests.post(API_URL, json=payload)

            if response.status_code == 200:
                data = response.json()

                st.success("✅ Email request sent successfully!")
                st.write("📨 Status:", data.get("status"))
                st.write("📌 Message:", data.get("message"))

            else:
                st.error("❌ Failed to connect to backend")

        except Exception as e:
            st.error(f"Error: {e}")