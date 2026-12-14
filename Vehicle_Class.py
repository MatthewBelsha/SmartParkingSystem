SIZE_ORDER = {"compact": 1, "medium": 2, "large": 3}


class InvalidVehicleError(ValueError):
    pass


class Vehicle:

    def __init__(self, plate: str, size: str, handicap: bool):
        self.__plate = plate
        self.__size = size
        self.__handicap = handicap

        self.validate()
        self.__plate = self.__plate.strip().upper()
        self.__size = self.__size.strip().lower()

    def validate(self):
        if not isinstance(self.__plate, str) or not self.__plate.strip():
            raise InvalidVehicleError("Invalid license plate.")

        if not isinstance(self.__size, str):
            raise InvalidVehicleError("Vehicle size must be a string.")

        if self.__size.strip().lower() not in SIZE_ORDER:
            raise InvalidVehicleError("Vehicle size must be compact, medium, or large.")

        if not isinstance(self.__handicap, bool):
            raise InvalidVehicleError("Handicap status must be True or False.")

    @property
    def plate(self) -> str:
        return self.__plate

    @property
    def size(self) -> str:
        return self.__size

    @property
    def handicap(self) -> bool:
        return self.__handicap

    def __str__(self) -> str:
        return (
            f"Vehicle: {self.__plate} | "
            f"Size: {self.__size} | "
            f"Handicap: {self.__handicap}"
        )
