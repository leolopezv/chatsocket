import os
from dotenv import load_dotenv
from typing import Annotated

from openai import OpenAI

from fastapi import FastAPI, Form, Request, WebSocket
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse

load_dotenv()

openai = OpenAI(api_key=os.getenv("OPENAI_API_SECRET_KEY"))

app = FastAPI()

templates = Jinja2Templates(directory="templates")

chat_responses = []

@app.get("/", response_class=HTMLResponse)
async def chat_page(request: Request):
    return templates.TemplateResponse("home.html", {"request": request, "chat_responses": chat_responses})


chat_log = [{'role': 'system', 'content': 'You tell jokes.'}]

@app.websocket("/ws")
async def chat(websocket: WebSocket):
    await websocket.accept()
    while True:
        user_input = await websocket.receive_text() # This line waits for user input from the WebSocket
        chat_log.append({"role": "user", "content": user_input})
        chat_responses.append(user_input)

        try:
            response = openai.chat.completions.create(
                model="gpt-4o-mini",
                messages=chat_log,
                temperature=0.6,
                stream=True,
            )

            ai_response = ''

            for chunk in response:
                token = chunk.choices[0].delta.content
                if token is not None:
                    ai_response += token
                    await websocket.send_text(token)
            chat_responses.append(ai_response)

        except Exception as e:
            await websocket.send_text(f"Error: {str(e)}")
            break

@app.post("/", response_class=HTMLResponse)
async def chat(request: Request, user_input: Annotated[str, Form()]):

    chat_log.append({'role': 'user', 'content': user_input})
    chat_responses.append(user_input)

    response = openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=chat_log,
        temperature=0.6,
    )

    bot_response = response.choices[0].message.content
    chat_log.append({'role': 'assistant', 'content': bot_response})
    chat_responses.append(bot_response)

    return templates.TemplateResponse("home.html", {"request": request, "chat_responses": chat_responses})

# install jinja2
# pip install jinja2
# install python-dotenv
# pip install python-dotenv
# install openai
# pip install openai
# install websockets
# pip install websockets
# install multipart
# pip install python-multipart

# Store all dependencies in requirements.txt
# pip freeze > requirements.txt # remove dependencies that are not needed