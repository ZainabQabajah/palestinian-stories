from fastapi import FastAPI, File
import os
import uuid
import tempfile
from openai import OpenAI

app = FastAPI(title="Palestinian Stories API")

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


async def transcribe_audio(audio_content: bytes) -> str:
    """صوت -> نص عربي باستخدام Whisper."""
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp_file:
        tmp_path = tmp_file.name
        tmp_file.write(audio_content)
        tmp_file.flush()
    
    try:
        with open(tmp_path, "rb") as f:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=f,
                language="ar"
            )
        return transcript.text
    finally:
        os.unlink(tmp_path)


async def rewrite_for_kids(original_text: str, age_group: str = "7-9") -> str:
    """نص عادي -> قصة أطفال آمنة."""
    prompt = f"""
    حول النص التالي إلى قصة أطفال عربية للفئة العمرية {age_group}:
    - لغة بسيطة وواضحة
    - حذف أو تلطيف أي مشاهد عنف أو تفاصيل صادمة
    - التركيز على الأمل، الصمود، التعاون، والهوية الفلسطينية
    - اجعل طول القصة تقريباً بين 200 و300 كلمة

    النص الأصلي:
    {original_text}
    """
    chat = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    return chat.choices[0].message.content


@app.get("/")
def root():
    return {"message": "Palestinian stories backend is running"}


@app.post("/upload-story")
async def upload_story(
    audio: bytes = File(...),
    age_group: str = "7-9"
):
    story_id = str(uuid.uuid4())
    
    original_text = await transcribe_audio(audio)
    kids_story = await rewrite_for_kids(original_text, age_group)

    return {
        "story_id": story_id,
        "original_text": original_text,
        "kids_story": kids_story,
        "age_group": age_group
    }
