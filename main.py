from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel, EmailStr
from typing import Optional
import asyncio
# Import our custom modules
from config import settings
from services.ai_service import ai_assistant
from services.rag_service import rag_assistant
from services.email_service import mailer
from utils.logger import agent_logger

app = FastAPI(title=settings.PROJECT_NAME)

# --- Request/Response schemas ---
class EmailRequest(BaseModel):
    sender_name: str
    recipient_email: EmailStr
    purpose: str
    tone: Optional[str] = "professional"

class EmailResponse(BaseModel):
    status: str
    message: str
    generated_subject: Optional[str] = None

# --- Helper Function for Background Processing ---
async def process_and_send(data: EmailRequest):
    """
    Handles the heavy lifting: RAG search, AI generation, and SMTP.
    Executed in the background to keep the API responsive.
    """
    try:
        # 1. Context Retrieval (RAG)
        agent_logger.info(f"Retrieving context for purpose: {data.purpose}")
        context = rag_assistant.get_relevant_context(data.purpose)

        # 2. AI Content Generation
        agent_logger.info("Generating email content via Gemini AI...")
        ai_result = await ai_assistant.generate_email(data.model_dump(), context)
        
        subject = ai_result.get("subject")
        body = ai_result.get("body")

        # 3. Email Sending
        agent_logger.info(f"Attempting to send email to {data.recipient_email}")
        success = mailer.send_email(data.recipient_email, subject, body)

        if success:
            agent_logger.info(f"Successfully sent email to {data.recipient_email}")
        else:
            agent_logger.error(f"Failed to send email to {data.recipient_email}")

    except Exception as e:
        agent_logger.error(f"Unexpected error in background task: {str(e)}")

# --- Endpoints ---

@app.get("/")
def health_check():
    return {"status": "online", "agent": settings.PROJECT_NAME}

@app.post("/generate-and-send/", response_model=EmailResponse)
async def handle_email_automation(request: EmailRequest, background_tasks: BackgroundTasks):
    """
    Primary endpoint: Trigger the RAG -> AI -> Email flow.
    """
    agent_logger.info(f"New request received from {request.sender_name}")
    
    # We add the heavy task to the background
    def run_async_task(data):
        asyncio.run(process_and_send(data))

    background_tasks.add_task(run_async_task, request)

    return EmailResponse(
        status="accepted",
        message="The email is being generated and will be sent shortly.",
        generated_subject="Processing..."
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)