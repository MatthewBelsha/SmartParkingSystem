
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from .RegisterModel import RegisterModel
from .parkingSpot import ParkingSpot
from .main import register_vehicle

@app.get("/api/registrations", include_in_schema=False)
async def getRegistrations(registrations: RegisterModel):
    # Retrieve the registrations for the current user from the database
    #registrations = getRegistrationsForUser(user.id)
    parkingSpot = ParkingSpot(registrations.carNumber, registrations.carSize, True, False);
    register_vehicle(parkingSpot)
    if registrations:
        return JSONResponse(content=[registration.dict() for registration in registrations])
    else:
        return JSONResponse(content={"message": "No registrations found for the current user."}, status_code=404)
