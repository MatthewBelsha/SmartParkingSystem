<<<<<<< Updated upstream
=======
from Vehicle_Class import InvalidVehicleError, SIZE_ORDER, Vehicle
from parkingLot import ParkingLot, ParkingOverflowError
from parkingSpot import ParkingSpot


def display_menu():
    print("\n========== SMART PARKING SYSTEM ==========")
    print("1. Park a vehicle")
    print("2. Release a vehicle")
    print("3. Display all parking spots")
    print("4. Display available parking spots")
    print("5. Display parked vehicles")
    print("6. Exit")
    print("==========================================")


def initialize_parking_lot():
    spots = [
        ParkingSpot(1, "compact"),
        ParkingSpot(2, "large"),
        ParkingSpot(3, "compact", accessible=True),
        ParkingSpot(4, "large", accessible=True),
        ParkingSpot(5, "compact"),
        ParkingSpot(6, "large"),
    ]

    return ParkingLot(spots=spots)


def register_vehicle(parking_lot):
    plate = input("Enter license plate: ")
    size = input(f"Enter vehicle size ({'/'.join(SIZE_ORDER)}): ")

    while True:
        answer = input(
            "Does the vehicle require accessible parking? (yes/no): "
        ).strip().lower()

        if answer in ("yes", "no"):
            break
        print("Invalid input. Please enter yes or no.")

    vehicle = Vehicle(plate, size, handicap=answer == "yes")
    spot = parking_lot.assign_spot(vehicle)
    print(f"Vehicle {vehicle.plate} successfully parked in spot {spot.id}.")


def release_vehicle(parking_lot):
    plate = input("Enter license plate: ").strip().upper()

    parking_lot.release_spot(plate)
    print(f"Vehicle {plate} successfully released.")


def display_spots(spots):
    if not spots:
        print("No parking spots to display.")
    for spot in spots:
        print(spot)


def display_parked_vehicles(parking_lot):
    parked = parking_lot.parked
    if not parked:
        print("No vehicles are parked.")
    for spot in parked.values():
        print(f"{spot.vehicle} | Spot {spot.id}")


def main():
    parking_lot = initialize_parking_lot()

    while True:
        display_menu()

        option = input("Select an option: ").strip()

        try:
            if option == "1":
                register_vehicle(parking_lot)

            elif option == "2":
                release_vehicle(parking_lot)

            elif option == "3":
                display_spots(parking_lot.spots)

            elif option == "4":
                display_spots([spot for spot in parking_lot.spots if spot.is_available()])

            elif option == "5":
                display_parked_vehicles(parking_lot)

            elif option == "6":
                print("Thank you for using Smart Parking System.")
                break

            else:
                print("Invalid option. Please select from 1 to 6.")

        except (InvalidVehicleError, ParkingOverflowError) as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    main()
>>>>>>> Stashed changes
