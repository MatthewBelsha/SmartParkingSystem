from Vehicle_Class import InvalidVehicleError, SIZE_ORDER, Vehicle
from parkingSpot import ParkingSpot


class InvalidSpotError(Exception):
    pass


class ParkingOverflowError(Exception):
    pass


LOT_TYPES = {"indoor", "outdoor"}


class ParkingLot:
    def __init__(self, lot_number=1, lot_type="outdoor", spots=None):
        if lot_type not in LOT_TYPES:
            raise ValueError(f"Invalid lot type: {lot_type}. Must be 'indoor' or 'outdoor'.")

        self.lot_number = lot_number
        self.lot_type = lot_type
        self.spots = []
        self.overflow = []

        if spots:
            for spot in spots:
                self.add_spot(spot)

    @property
    def parked(self):
        """Return the occupied spots indexed by license plate."""
        return {spot.vehicle.plate: spot for spot in self.spots if not spot.is_available()}

    def add_spot(self, spot):
        if not isinstance(spot, ParkingSpot):
            raise InvalidSpotError(f"Invalid parking spot: {spot}")
        if any(s.id == spot.id for s in self.spots):
            raise InvalidSpotError(f"Duplicate spot ID: {spot.id}")
        if not spot.is_available() and spot.vehicle.plate in self.parked:
            raise InvalidSpotError(f"Vehicle already parked: {spot.vehicle.plate}")
        self.spots.append(spot)

    def check_availability(self, vehicle_size, handicap=False):
        if not isinstance(vehicle_size, str) or vehicle_size not in SIZE_ORDER:
            raise InvalidVehicleError(f"Invalid vehicle size: {vehicle_size}")
        if not isinstance(handicap, bool):
            raise InvalidVehicleError("Handicap status must be True or False.")

        available = [
            spot for spot in self.spots
            if spot.is_available() and spot.can_accommodate(vehicle_size, handicap)
        ]
        return sorted(available, key=lambda spot: SIZE_ORDER[spot.size])

    def assign_spot(self, vehicle):
        if not isinstance(vehicle, Vehicle):
            raise InvalidVehicleError(f"Invalid vehicle: {vehicle}")
        if vehicle.plate in self.parked:
            raise InvalidVehicleError(f"Vehicle already parked: {vehicle.plate}")

        available_spots = self.check_availability(vehicle.size, vehicle.handicap)
        if not available_spots:
            self.overflow.append(vehicle)
            raise ParkingOverflowError(f"No available spot for vehicle {vehicle.plate} ({vehicle.size})")

        spot = available_spots[0]
        spot.assign_vehicle(vehicle)
        return spot

    def release_spot(self, plate):
        spot = self._find_parked_spot(plate)
        spot.release_vehicle()
        return spot

    def get_vehicle_location(self, plate):
        spot = self._find_parked_spot(plate)
        return {"lot_number": self.lot_number, "lot_type": self.lot_type, "spot_id": spot.id}

    def _find_parked_spot(self, plate):
        if not isinstance(plate, str) or not plate.strip():
            raise InvalidVehicleError("Invalid license plate.")
        spot = self.parked.get(plate.strip().upper())
        if spot is None:
            raise InvalidVehicleError(f"Vehicle not found: {plate}")
        return spot

    def process_vehicles(self, vehicles):
        for vehicle in vehicles:
            try:
                spot = self.assign_spot(vehicle)
                print(f"Assigned {vehicle.plate} to Lot {self.lot_number} ({self.lot_type}), spot {spot.id}")
            except (InvalidVehicleError, ParkingOverflowError) as e:
                print(f"Error: {e}")
