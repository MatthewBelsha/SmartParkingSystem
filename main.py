from Vehicle_Class import Vehicle
from parkingSpot import ParkingSpot
from parkingLot import ParkingLot


def initialize_parking_lot():
    return ParkingLot(spots=[
        ParkingSpot(1, "compact"),
        ParkingSpot(2, "large"),
        ParkingSpot(3, "compact", accessible=True),
        ParkingSpot(4, "large", accessible=True),
        ParkingSpot(5, "compact"),
        ParkingSpot(6, "large"),
    ])

def display_menu():
    print("\n========== SMART PARKING SYSTEM ==========")
    print("1. Park a vehicle")
    print("2. Release a vehicle")
    print("3. Display indoor parking spots")
    print("4. Display outdoor parking spots")
    print("5. Display parked vehicles")
    print("6. Exit")
    print("==========================================")


def register_vehicle(parking_lot):
    plate = input("Enter license plate: ")
    size = input("Enter vehicle size (compact / medium / large): ")

    while True:
        answer = input(
            "Does the vehicle require accessible parking? (yes/no): "
        ).strip().lower()

        if answer == "yes":
            handicap = True
            break

        elif answer == "no":
            handicap = False
            break

        else:
            print("Invalid input. Please enter yes or no.")

    vehicle = Vehicle(plate, size, handicap)

    spot = parking_lot.assign_vehicle(vehicle)

    print(f"Vehicle {vehicle.plate} successfully parked in {spot.id}.")


def release_vehicle(parking_lot):
    plate = input("Enter license plate: ").strip().upper()

    if parking_lot.release_vehicle(plate):
        print(f"Vehicle {plate} successfully released.")
    else:
        print(f"Vehicle {plate} was not found.")


def main():
    parking_lot = initialize_parking_lot()

    #exception handlers InvalidVehicleError,InvalidParkingSpotError,ParkingFullError    


    while True:
        display_menu()

        option = input("Select an option: ").strip()

        try:
            if option == "1":
                register_vehicle(parking_lot)

            elif option == "2":
                release_vehicle(parking_lot)

            elif option == "3":
                parking_lot.display_status()

            elif option == "4":
                parking_lot.display_available_spots()

            elif option == "5":
                parking_lot.display_parked_vehicles()

            elif option == "6":
                print("Thank you for using Smart Parking System.")
                break

            else:
                print("Invalid option. Please select from 1 to 6.")

        except (InvalidVehicleError,
                InvalidParkingSpotError,
                ParkingFullError) as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()  
