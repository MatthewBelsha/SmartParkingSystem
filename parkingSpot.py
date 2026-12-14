from Vehicle_Class import InvalidVehicleError, SIZE_ORDER, Vehicle


class ParkingSpot:
    def __init__(self, id, size, *, accessible=False):
        if not isinstance(size, str) or size not in SIZE_ORDER:
            raise ValueError("Spot size must be compact, medium, or large.")
        if not isinstance(id, int) or isinstance(id, bool) or id <= 0:
            raise ValueError("Spot ID must be a positive integer.")
        if not isinstance(accessible, bool):
            raise ValueError("Spot accessibility must be True or False.")

        self.id = id
        self.size = size
        self.accessible = accessible
        self.vehicle = None

    def is_available(self):
        return self.vehicle is None

    def size_check(self, vehicle_size):
        return SIZE_ORDER[vehicle_size] <= SIZE_ORDER[self.size]

    def can_accommodate(self, vehicle_size, handicap):
        return self.accessible == handicap and self.size_check(vehicle_size)

    def assign_vehicle(self, vehicle):
        if not isinstance(vehicle, Vehicle):
            raise InvalidVehicleError(f"Invalid vehicle: {vehicle}")
        if not self.is_available():
            raise ValueError("Parking spot is already occupied.")
        if not self.can_accommodate(vehicle.size, vehicle.handicap):
            raise ValueError(
                "This parking spot does not match the vehicle's size or accessibility needs."
            )

        self.vehicle = vehicle

    def release_vehicle(self):
        if self.is_available():
            raise ValueError("Parking spot is already empty.")

        vehicle = self.vehicle
        self.vehicle = None
        return vehicle

    def __str__(self):
        if self.is_available():
            status = "Available"
        else:
            status = f"Occupied by {self.vehicle.plate}"
        spot_type = f"{self.size}, accessible" if self.accessible else self.size
        return f"Spot {self.id} ({spot_type}): {status}"
