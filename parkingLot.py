from concurrent.futures import ThreadPoolExecutor


class InvalidSpotError(Exception):
    pass


class InvalidVehicleError(Exception):
    pass


class ParkingOverflowError(Exception):
    pass


SIZE_ORDER = {"compact": 1, "medium": 2, "large": 3}
LOT_TYPES = {"indoor", "outdoor"}


class ParkingLot:
    def __init__(self, lot_number=1, lot_type="outdoor", spots=None):
        if lot_type not in LOT_TYPES:
            raise ValueError(f"Invalid lot type: {lot_type}. Must be 'indoor' or 'outdoor'.")

        self.lot_number = lot_number
        self.lot_type = lot_type
        self.spots = []
        self.parked = {}
        self.overflow = []

        if spots:
            for spot in spots:
                self.add_spot(spot)

    def add_spot(self, spot):
        if not spot or not spot.id or spot.size not in SIZE_ORDER or not isinstance(spot.available, bool):
            raise InvalidSpotError(f"Invalid parking spot: {spot}")
        if any(s.id == spot.id for s in self.spots):
            raise InvalidSpotError(f"Duplicate spot ID: {spot.id}")
        self.spots.append(spot)

    def check_availability(self, vehicle_size):
        if vehicle_size not in SIZE_ORDER:
            raise InvalidVehicleError(f"Invalid vehicle size: {vehicle_size}")

        def fits(spot):
            return spot.available and SIZE_ORDER[spot.size] >= SIZE_ORDER[vehicle_size]

        with ThreadPoolExecutor() as executor:
            results = list(executor.map(fits, self.spots))

        available = [spot for spot, ok in zip(self.spots, results) if ok]
        available.sort(key=lambda s: SIZE_ORDER[s.size])
        return available

    def assign_spot(self, vehicle):
        if not vehicle or not vehicle.plate or vehicle.size not in SIZE_ORDER:
            raise InvalidVehicleError(f"Invalid vehicle: {vehicle}")
        if vehicle.plate in self.parked:
            raise InvalidVehicleError(f"Vehicle already parked: {vehicle.plate}")

        available_spots = self.check_availability(vehicle.size)
        if not available_spots:
            self.overflow.append(vehicle)
            raise ParkingOverflowError(f"No available spot for vehicle {vehicle.plate} ({vehicle.size})")

        spot = available_spots[0]
        spot.available = False
        self.parked[vehicle.plate] = spot
        return spot

    def release_spot(self, plate):
        if plate not in self.parked:
            raise InvalidVehicleError(f"Vehicle not found: {plate}")

        spot = self.parked.pop(plate)
        spot.available = True
        return spot

    def get_vehicle_location(self, plate):
        if plate not in self.parked:
            raise InvalidVehicleError(f"Vehicle not found: {plate}")

        spot = self.parked[plate]
        return {"lot_number": self.lot_number, "lot_type": self.lot_type, "spot_id": spot.id}

    def process_vehicles(self, vehicles):
        for vehicle in vehicles:
            try:
                spot = self.assign_spot(vehicle)
                print(f"Assigned {vehicle.plate} to Lot {self.lot_number} ({self.lot_type}), spot {spot.id}")
            except (InvalidVehicleError, ParkingOverflowError) as e:
                print(f"Error: {e}")
