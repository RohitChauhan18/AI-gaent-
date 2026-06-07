import os

from dotenv import load_dotenv
from fastapi import FastAPI, Form
from fastapi.responses import PlainTextResponse
from twilio.twiml.voice_response import Gather, VoiceResponse

from .ai_agent import generate_response

load_dotenv()

app = FastAPI(title="AI Calling Assistant")


@app.post("/voice")
async def voice():
    response = VoiceResponse()
    gather = Gather(
        input="speech",
        action="/gather",
        method="POST",
        timeout=5,
        speech_timeout="auto",
    )
    gather.say(
        "Hello. I am your AI calling assistant. Please tell me how I can help you today.",
        voice="alice",
    )
    response.append(gather)
    response.say("I did not receive your response. Goodbye.", voice="alice")
    return PlainTextResponse(str(response), media_type="application/xml")


@app.post("/gather")
async def gather(SpeechResult: str = Form(None)):
    response = VoiceResponse()
    if not SpeechResult:
        response.say("Sorry, I did not hear you clearly. Please try again later.", voice="alice")
        return PlainTextResponse(str(response), media_type="application/xml")

    ai_text = generate_response(SpeechResult)
    response.say(ai_text, voice="alice")
    response.hangup()
    return PlainTextResponse(str(response), media_type="application/xml")


def main() -> None:
    import uvicorn

    uvicorn.run(
        "ai_voice_bot.app:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8000)),
        reload=True,
    )
