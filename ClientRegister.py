#client register on  the web, 1, car number,  car size, phone number, booking time
#the requirements are use bootstrap, and Jquery to build the web, sperate the js and html. file under the StaticWeb folder
#create start up code in the ClientRegister.py file, and run the web on localhost:5000
#after registration, to show the status and cutdown time of the parking, only for customers, 
#after time out, show two opertions, one is continue booking, another is to exit the parking
from pathlib import Path

from ParkingSlotThreadPool import create_server


if __name__ == "__main__":
	static_dir = Path(__file__).resolve().parent / "StaticWeb"
	server = create_server(static_dir, host="127.0.0.1", port=5000)
	print("Parking registration page running at http://localhost:5000")
	try:
		server.serve_forever()
	except KeyboardInterrupt:
		print("\nStopping parking registration server.")
	finally:
		server.server_close()