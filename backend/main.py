from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import os

app = FastAPI(title="Contact Form - Send Email")

# Allow frontend (for testing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for dev you can keep "*" ; in production restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

load_dotenv()
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
RECEIVER_EMAIL = os.getenv("RECEIVER_EMAIL")

class ContactForm(BaseModel):
    firstname: str
    lastname: str
    email: str
    message: str

# Temporary memory storage so you can view submissions in Swagger
stored_submissions: list[dict] = []

@app.post("/send-email")
async def send_email(form: ContactForm):
    #store in in-memory list (so you can view later via GET)
    stored_submissions.append(form.dict())

    #print to terminal for quick debug
    print("\n New contact form submission received:")
    print(form.dict())

    print(RECEIVER_EMAIL)

    #prepare email content
    subject = f"New Contact Form: {form.firstname} {form.lastname}"
    body = f"""You received a new message from your website contact form:
            Name: {form.firstname} 
            Last Name: {form.lastname}
            Email (from user): {form.email}
            Message:{form.message}"""

    msg = MIMEMultipart()
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECEIVER_EMAIL
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    # send email via Gmail SMTP
    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.ehlo()
            server.starttls()   # secure connection
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)

        return {"status": "success", "message": " Mail sent and data stored successfully!"}
    except Exception as e:
        # print the error in terminal and still return response to frontend
        print(" Error sending mail:", e)

        return {
            "status": "error", "message": " Mail sending failed. See server logs.", "error": str(e)
            }

@app.get("/get-all-data")
async def get_all_data():
    """View stored submissions inside Swagger (temporary, in-memory)."""
    return {"all_submissions": stored_submissions}
  
#   python -m uvicorn main:app --reload
