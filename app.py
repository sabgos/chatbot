from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import openai
import os
from dotenv import load_dotenv

load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

app = FastAPI()

@app.get("/", response_class=HTMLResponse)
def home():
    html_content = """
    <html>
    <head>
        <title>Simple AI Chatbot</title>
        <style>
            body { font-family: Arial; margin: 40px; }
            #chat { width: 100%; height: 300px; border: 1px solid #ccc; overflow-y: auto; padding: 10px; }
            input { width: 80%; padding: 10px; }
            button { padding: 10px; }
        </style>
    </head>
    <body>
        <h2>💬 Simple AI Chatbot</h2>
        <div id="chat"></div>
        <br>
        <input id="message" placeholder="Type your message..." />
        <button onclick="sendMessage()">Send</button>
        <script>
            async function sendMessage() {
                let msg = document.getElementById('message').value;
                let chat = document.getElementById('chat');
                chat.innerHTML += "<b>You:</b> " + msg + "<br>";

                let response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({message: msg})
                });
                let data = await response.json();
                chat.innerHTML += "<b>Bot:</b> " + data.reply + "<br><br>";
                document.getElementById('message').value = '';
                chat.scrollTop = chat.scrollHeight;
            }
        </script>
    </body>
    </html>
    """
    return html_content


@app.post("/chat")
async def chat(request: Request):
    data = await request.json()
    user_message = data["message"]

    completion = openai.ChatCompletion.create(
        model="gpt-4o-mini",  # or "gpt-3.5-turbo"
        messages=[
            {"role": "system", "content": "You are a helpful and friendly chatbot."},
            {"role": "user", "content": user_message},
        ],
    )

    bot_reply = completion.choices[0].message["content"]
    return {"reply": bot_reply}
