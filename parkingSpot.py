#Parking spot management system
# This Class is used to manage the parking spots in a parking lot.
# It keeps track of the available spots, occupied spots, 
# It provides methods to add or remove vehicles from the parking lot.
# It will use ID, Size, and Availability of the parking
#  spots.

import Vehicle_Class

#Constructor for the ParkingSpot class
class ParkingSpot:
    def __init__(self, id, size, accessible=False):
        
        #Validates the size and spot_id parameters
        if size not in ("compact", "medium", "large"):
            raise ValueError("Size must be 'compact', 'medium', or 'large'.")

        #Validates the spot_id parameter to ensure it is a positive integer
        if not isinstance(id, int) or id <= 0:
            raise ValueError("Spot ID must be a positive integer.")
        self.id = id
        self.size = size
        self.accessible = accessible
        #initialize the spot as empty
        self.vehicle = None
    
    #checks if the parking spot is available
    def is_available(self):
        return self.vehicle is None
    
    #checks if the vehicle can fit in the parking spot
    def size_check(self, vehicle_size):
        sizes = Vehicle_Class.SIZE_ORDER
        return sizes[vehicle_size] <= sizes[self.size]

    def can_fit(self, vehicle):
        return self.size_check(vehicle.size) and (
        not vehicle.handicap or self.accessible)


    #Checks if the part spot is occupied and returns a valueError if 
    # the spot is occupied or if the vehicle is too large for the spot
    def assign_vehicle(self, vehicle):
        if not self.is_available():
            raise ValueError("Parking spot is already occupied.")

        if not self.size_check(vehicle.size):
            raise ValueError("Vehicle size is too large for this parking spot.")

        if vehicle.handicap and not self.accessible:
            raise ValueError("Vehicle requires accessible parking, but this spot is not accessible.")

        self.vehicle = vehicle

    #Releases the vehicle from the parking spot and returns the vehicle object
    def release_vehicle(self):
        if self.is_available():
            raise ValueError("Parking spot is already empty.")
        self.vehicle = None
        vehicle = self.vehicle

    #Returns a string representation of the parking spot
    # including its ID, size, and availability status
    def __str__(self):
        if self.is_available():
            status = "Available"
        else:
            status = f"Occupied by {self.vehicle.plate}"
        return f"Spot {self.id} ({self.size}): {status}"