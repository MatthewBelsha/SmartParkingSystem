from concurrent.futures import ThreadPoolExecutor
from threading import Lock

from Vehicle_Class import InvalidVehicleError, Vehicle

# custom exceptions
class InvalidParkingSpotError(Exception):
    pass

class ParkingFullError(Exception):
    pass

class ParkingLot:
    # create the parking lot
    def __init__(self, spots=None, lot_number=1, lot_type="outdoor"):
        if lot_type not in ("indoor", "outdoor"):
            raise ValueError("Lot type must be 'indoor' or 'outdoor'.")

        self.spots = spots if spots is not None else []
        self.lot_number = lot_number
        self.lot_type = lot_type
        self.overflow = []
        self._occupancy_lock = Lock()

    # check open spots in parallel
    def check_available_spots(self, vehicle):
        if not isinstance(vehicle, Vehicle):
            raise InvalidVehicleError("Expected a Vehicle.")

        def can_fit(spot):
            return spot.is_available() and spot.can_fit(vehicle)

        with ThreadPoolExecutor() as executor:
            results = list(executor.map(can_fit, self.spots))

        return [spot for spot, ok in zip(self.spots, results) if ok]

    # park a car in the first compatible open spot
    def assign_vehicle(self, vehicle):
        with self._occupancy_lock:
            available = self.check_available_spots(vehicle)
            if self._find_vehicle_spot(vehicle.plate) is not None:
                raise InvalidVehicleError(f"Vehicle already parked: {vehicle.plate}")
            if not available:
                self.overflow.append(vehicle)
                raise ParkingFullError(
                    f"No compatible spot in lot {self.lot_number} for vehicle {vehicle.plate}."
                )

            spot = available[0]
            spot.assign_vehicle(vehicle)
            return spot

    # remove a car from its spot
    def release_vehicle(self, plate):
        with self._occupancy_lock:
            spot = self._find_vehicle_spot(plate)
            if spot is None:
                return False
            spot.release_vehicle()
            return True

    # find which lot and spot a car is in
    def get_vehicle_location(self, plate):
        spot = self._find_vehicle_spot(plate)
        if spot is None:
            return None
        return {"lot_number": self.lot_number, "lot_type": self.lot_type, "spot_id": spot.id}

    def _find_vehicle_spot(self, plate):
        if not isinstance(plate, str):
            return None
        plate = plate.strip().upper()
        for spot in self.spots:
            vehicle = spot.vehicle
            if vehicle is not None and vehicle.plate == plate:
                return spot
        return None

    # show all spots
    def display_status(self):
        print(f"--- Lot {self.lot_number} ({self.lot_type}) ---")
        for spot in self.spots:
            print(spot)

    # show open spots
    def display_available_spots(self):
        print(f"--- Available Spots in Lot {self.lot_number} ({self.lot_type}) ---")
        for spot in self.spots:
            if spot.is_available():
                print(spot)

    # show parked cars
    def display_parked_vehicles(self):
        print(f"--- Parked Vehicles in Lot {self.lot_number} ({self.lot_type}) ---")
        for spot in self.spots:
            if not spot.is_available():
                print(f"Lot {self.lot_number} ({self.lot_type}) | Spot {spot.id}: {spot.vehicle.plate}")
