from fastapi import FastAPI

app = FastAPI(title="Docker Doctor")

@app.get("/")
def home():
    return {
        "project":"Docker Doctor"
    }
