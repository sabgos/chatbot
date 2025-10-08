from fastapi import FastAPI, Form
from fastapi.responses import PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware
from twilio.twiml.messaging_response import MessagingResponse
import openai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI()

# Allow CORS (optional)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Set OpenAI API key
openai.api_key = os.getenv("OPENAI_API_KEY")

# === Helper function for GPT response (new API syntax) ===
def get_ai_reply(message: str) -> str:
    try:
        completion = openai.chat.completions.create(
            model="gpt-4o-mini",  # or "gpt-4"
            messages=[
                {"role": "system", "content": "You are a helpful business support assistant for a company. Be polite, concise, and professional."},
                {"role": "user", "content": message}
            ],
            max_tokens=200,
            temperature=0.6
        )
        # Extract AI reply
        return completion.choices[0].message["content"].strip()
    except Exception as e:
        return f"⚠ Sorry, I encountered an issue: {str(e)}"

# === WhatsApp webhook endpoint ===
@app.post("/whatsapp")
async def whatsapp_webhook(Body: str = Form(...)):
    incoming_msg = Body.strip()
    response = MessagingResponse()
    msg = response.message()

    # Basic keyword routing
    if "price" in incoming_msg.lower():
        reply = "💰 Our pricing starts at $49/month for the standard plan. Would you like details for enterprise options?"
    elif "support" in incoming_msg.lower():
        reply = "🛠️ You can reach our 24x7 support at support@company.com or ask me directly here!"
    elif "refund" in incoming_msg.lower():
        reply = "💳 Please provide your order ID so I can assist you with the refund process."
    else:
        # Pass to GPT for intelligent handling
        reply = get_ai_reply(incoming_msg)
    
    msg.body(reply)
    return PlainTextResponse(str(response))

# === Optional root endpoint for testing ===
@app.get("/")
def home():
    return {"message": "✅ WhatsApp AI Bot is running. Send a message via Twilio Sandbox to test!"}
