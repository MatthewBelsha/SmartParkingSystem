#Parking spot management system
# This Class is used to manage the parking spots in a parking lot.
# It keeps track of the available spots, occupied spots, 
# It provides methods to add or remove vehicles from the parking lot.
# It will use ID, Size, and Availability of the parking
#  spots.


from symtable import Class


Class ParkingSpot:
    def __init__(self, spot_id, size):
        self.spot_id = spot_id
        self.size = size
        self.vehicle = None

    def is_available(self):
        return self.vehicle is None
