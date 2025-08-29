from fastapi import FastAPI
from schema.image import ImageRequest
from routes.image_route import router as image_router
from dotenv import load_dotenv
import os


load_dotenv()
app = FastAPI(title=os.getenv("APP_NAME", "FastAPI"))

app.include_router(image_router)

@app.get('/')
def read():
    return {"hello": "world", "port": os.getenv("APP_PORT")}
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=os.getenv("APP_HOST"), port = int(os.getenv("APP_PORT", 8000)))