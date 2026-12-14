"""Validation and parking-booking business rules."""

from __future__ import annotations

import hashlib
import re
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone
from typing import Any

from ClientOperationRepository import ClientOperationRepository


class ApiError(Exception):
	"""An expected API error with an HTTP status code."""

	def __init__(self, status_code: int, message: str) -> None:
		super().__init__(message)
		self.status_code = status_code
		self.message = message


class ClientOperationService:
	"""Validate requests and apply booking state transitions."""

	ALLOWED_CAR_SIZES = {"Compact", "Medium", "Large"}
	ALLOWED_DURATIONS = {1, 2, 4, 8}
	PHONE_PATTERN = re.compile(r"[+0-9(). \-]{7,24}")

	def __init__(self, repository: ClientOperationRepository | None = None) -> None:
		self.repository = repository or ClientOperationRepository()

	@staticmethod
	def _now() -> datetime:
		return datetime.now(timezone.utc)

	@staticmethod
	def _iso(value: datetime) -> str:
		return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

	@staticmethod
	def _parse_datetime(value: Any) -> datetime:
		if not isinstance(value, str) or not value.strip():
			raise ApiError(400, "Booking time must be an ISO 8601 date-time.")
		try:
			parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
		except ValueError as error:
			raise ApiError(400, "Booking time must be a valid ISO 8601 date-time.") from error
		if parsed.tzinfo is None:
			raise ApiError(400, "Booking time must include a timezone.")
		return parsed.astimezone(timezone.utc)

	@classmethod
	def _status(cls, booking: dict[str, Any]) -> dict[str, Any]:
		now = cls._now()
		arrival = cls._parse_datetime(booking["arrival_at"])
		parking_end = cls._parse_datetime(booking["parking_ends_at"])

		if booking["exited_at"]:
			status = "ended"
			target = None
		elif now < arrival:
			status = "confirmed"
			target = arrival
		elif now < parking_end:
			status = "active"
			target = parking_end
		else:
			status = "expired"
			target = None

		remaining_seconds = max(0, int((target - now).total_seconds() + 0.999)) if target else 0
		return {
			"status": status,
			"remainingSeconds": remaining_seconds,
			"countdownTarget": cls._iso(target) if target else None,
			"continueAllowed": status == "expired",
			"exitAllowed": status in {"active", "expired"},
		}

	@classmethod
	def _booking_response(cls, booking: dict[str, Any]) -> dict[str, Any]:
		response = {
			"bookingId": booking["booking_id"],
			"reference": booking["reference"],
			"carNumber": booking["car_number"],
			"carSize": booking["car_size"],
			"scheduledArrival": booking["arrival_at"],
			"durationHours": booking["duration_hours"],
			"parkingEndsAt": booking["parking_ends_at"],
			"exitedAt": booking["exited_at"],
		}
		response.update(cls._status(booking))
		return response

	def register(self, payload: dict[str, Any]) -> dict[str, Any]:
		car_number = str(payload.get("carNumber", "")).strip().upper()
		car_size = payload.get("carSize")
		phone_number = str(payload.get("phoneNumber", "")).strip()
		duration_value = payload.get("durationHours")

		if not car_number or len(car_number) > 15:
			raise ApiError(400, "Car number is required and must be 15 characters or fewer.")
		if not isinstance(car_size, str) or car_size not in self.ALLOWED_CAR_SIZES:
			raise ApiError(400, "Car size must be Compact, Medium, or Large.")
		if not self.PHONE_PATTERN.fullmatch(phone_number):
			raise ApiError(400, "Enter a valid phone number.")
		if isinstance(duration_value, bool):
			raise ApiError(400, "Parking duration must be 1, 2, 4, or 8 hours.")
		if isinstance(duration_value, float) and not duration_value.is_integer():
			raise ApiError(400, "Parking duration must be 1, 2, 4, or 8 hours.")
		try:
			duration_hours = int(duration_value)
		except (TypeError, ValueError) as error:
			raise ApiError(400, "Parking duration must be 1, 2, 4, or 8 hours.") from error
		if duration_hours not in self.ALLOWED_DURATIONS:
			raise ApiError(400, "Parking duration must be 1, 2, 4, or 8 hours.")

		arrival = self._parse_datetime(payload.get("bookingTime"))
		now = self._now()
		if arrival <= now:
			raise ApiError(400, "Booking time must be in the future.")

		booking_id = secrets.token_urlsafe(18)
		access_token = secrets.token_urlsafe(32)
		record = {
			"booking_id": booking_id,
			"reference": "PK-" + secrets.token_hex(3).upper(),
			"access_token_hash": hashlib.sha256(access_token.encode("utf-8")).hexdigest(),
			"car_number": car_number,
			"car_size": car_size,
			"phone_number": phone_number,
			"arrival_at": self._iso(arrival),
			"duration_hours": duration_hours,
			"parking_ends_at": self._iso(arrival + timedelta(hours=duration_hours)),
			"exited_at": None,
			"created_at": self._iso(now),
		}
		try:
			created = self.repository.create_booking(record)
		except sqlite3.IntegrityError as error:
			raise ApiError(409, "A booking reference conflict occurred. Please retry.") from error

		response = self._booking_response(created)
		response["accessToken"] = access_token
		return response

	def _authorized_booking(self, booking_id: str, access_token: str) -> dict[str, Any]:
		if not access_token:
			raise ApiError(401, "A customer access token is required.")
		booking = self.repository.get_booking(booking_id)
		if booking is None:
			raise ApiError(404, "Booking was not found.")
		token_hash = hashlib.sha256(access_token.encode("utf-8")).hexdigest()
		if not secrets.compare_digest(token_hash, booking["access_token_hash"]):
			raise ApiError(403, "This customer token cannot access the booking.")
		return booking

	def countdown(self, booking_id: str, access_token: str) -> dict[str, Any]:
		return self._booking_response(self._authorized_booking(booking_id, access_token))

	def continue_booking(self, booking_id: str, access_token: str) -> dict[str, Any]:
		booking = self._authorized_booking(booking_id, access_token)
		if self._status(booking)["status"] != "expired":
			raise ApiError(409, "Parking time must expire before it can be continued.")

		new_end = self._now() + timedelta(hours=booking["duration_hours"])
		updated = self.repository.update_parking_end(booking_id, self._iso(new_end))
		if updated is None:
			raise ApiError(404, "Booking was not found.")
		return self._booking_response(updated)

	def exit_parking(self, booking_id: str, access_token: str) -> dict[str, Any]:
		booking = self._authorized_booking(booking_id, access_token)
		status = self._status(booking)["status"]
		if status == "confirmed":
			raise ApiError(409, "Parking cannot be exited before the scheduled arrival.")
		if status != "ended":
			updated = self.repository.mark_exited(booking_id, self._iso(self._now()))
			if updated is None:
				raise ApiError(404, "Booking was not found.")
			booking = updated
		return self._booking_response(booking)
