
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Palestinian stories backend is running"}
