import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
import edge_tts

app = FastAPI()

# This tells the cloud server it is safe to talk to your public website domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_methods=["*"],
    allow_headers=["*"],
)

# Secures your key using the cloud's internal environment vault
GOOGLE_API_KEY = os.environ.get("GEMINI_API_KEY")
genai.configure(api_key=GOOGLE_API_KEY)

voiceover_instructions = (
    "You are a master narration scriptwriter. Output ONLY the story text to be spoken aloud. "
    "Never use headers, bullet points, emojis, or markdown symbols like **."
)
brain_model = genai.GenerativeModel('gemini-3.1-flash-lite', system_instruction=voiceover_instructions)

class ScriptRequest(BaseModel):
    prompt: str
    voice: str

@app.post("/generate-voiceover")
async def generate_voiceover_endpoint(request: ScriptRequest):
    try:
        response = brain_model.generate_content(request.prompt)
        clean_text = response.text
        
        output_path = "cloud_voiceover.mp3"
        communicate = edge_tts.Communicate(text=clean_text, voice=request.voice, rate="-10%")
        await communicate.save(output_path)
        
        return FileResponse(path=output_path, media_type="audio/mpeg", filename="my_ai_voiceover.mp3")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))