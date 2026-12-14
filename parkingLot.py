from concurrent.futures import ThreadPoolExecutor


# custom exceptions
class InvalidVehicleError(Exception):
    pass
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

    # check open spots in parallel
    def check_available_spots(self, vehicle):
        def can_fit(spot):
            return spot.is_available() and spot.size_check(vehicle.size)

        with ThreadPoolExecutor() as executor:
            results = list(executor.map(can_fit, self.spots))

        return [spot for spot, ok in zip(self.spots, results) if ok]

    # park a car in the first open spot
    def assign_vehicle(self, vehicle):
        available = self.check_available_spots(vehicle)

        # handle full lot
        if not available:
            self.overflow.append(vehicle)
            raise ParkingFullError(f"Lot {self.lot_number} is full for vehicle {vehicle.plate}.")

        spot = available[0]
        spot.assign_vehicle(vehicle)
        return spot

    # remove a car from its spot
    def release_vehicle(self, plate):
        for spot in self.spots:
            if not spot.is_available() and spot.vehicle.plate == plate:
                spot.release_vehicle()
                return True
        return False

    # find which lot and spot a car is in
    def get_vehicle_location(self, plate):
        for spot in self.spots:
            if not spot.is_available() and spot.vehicle.plate == plate:
                return {"lot_number": self.lot_number, "lot_type": self.lot_type, "spot_id": spot.id}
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
