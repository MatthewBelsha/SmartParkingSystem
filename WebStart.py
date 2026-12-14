from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from .RegisterModel import RegisterModel
from .parkingSpot import ParkingSpot
from .main import register_vehicle

app = FastAPI(title="My API", version="1.0.0")
app.mount("/static", StaticFiles(directory="StaticWeb"), name="static")

@app.get("/index", include_in_schema=False)
async def index():
    return FileResponse("StaticWeb/index.html")
