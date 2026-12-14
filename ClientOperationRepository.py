"""SQLite persistence for customer parking bookings."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator


class ClientOperationRepository:
	"""Own the SQLite schema and booking CRUD operations."""

	def __init__(self, database_path: str | Path | None = None) -> None:
		self.database_path = Path(database_path or Path(__file__).with_name("parking_bookings.sqlite3"))
		self.database_path.parent.mkdir(parents=True, exist_ok=True)
		self._initialize_database()

	@contextmanager
	def _connection(self) -> Iterator[sqlite3.Connection]:
		connection = sqlite3.connect(self.database_path, timeout=10)
		connection.row_factory = sqlite3.Row
		try:
			yield connection
			connection.commit()
		except Exception:
			connection.rollback()
			raise
		finally:
			connection.close()

	def _initialize_database(self) -> None:
		with self._connection() as connection:
			connection.execute(
				"""
				CREATE TABLE IF NOT EXISTS bookings (
					booking_id TEXT PRIMARY KEY,
					reference TEXT NOT NULL UNIQUE,
					access_token_hash TEXT NOT NULL,
					car_number TEXT NOT NULL,
					car_size TEXT NOT NULL,
					phone_number TEXT NOT NULL,
					arrival_at TEXT NOT NULL,
					duration_hours INTEGER NOT NULL,
					parking_ends_at TEXT NOT NULL,
					exited_at TEXT,
					created_at TEXT NOT NULL
				)
				"""
			)

	def create_booking(self, booking: dict[str, Any]) -> dict[str, Any]:
		with self._connection() as connection:
			connection.execute(
				"""
				INSERT INTO bookings (
					booking_id, reference, access_token_hash, car_number, car_size,
					phone_number, arrival_at, duration_hours, parking_ends_at, exited_at, created_at
				) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
				""",
				(
					booking["booking_id"],
					booking["reference"],
					booking["access_token_hash"],
					booking["car_number"],
					booking["car_size"],
					booking["phone_number"],
					booking["arrival_at"],
					booking["duration_hours"],
					booking["parking_ends_at"],
					booking["exited_at"],
					booking["created_at"],
				),
			)
			row = connection.execute(
				"SELECT * FROM bookings WHERE booking_id = ?",
				(booking["booking_id"],),
			).fetchone()
			return dict(row) if row is not None else {}

	def get_booking(self, booking_id: str) -> dict[str, Any] | None:
		with self._connection() as connection:
			row = connection.execute(
				"SELECT * FROM bookings WHERE booking_id = ?",
				(booking_id,),
			).fetchone()
			return dict(row) if row is not None else None

	def update_parking_end(self, booking_id: str, parking_ends_at: str) -> dict[str, Any] | None:
		with self._connection() as connection:
			connection.execute(
				"UPDATE bookings SET parking_ends_at = ? WHERE booking_id = ?",
				(parking_ends_at, booking_id),
			)
			row = connection.execute(
				"SELECT * FROM bookings WHERE booking_id = ?",
				(booking_id,),
			).fetchone()
			return dict(row) if row is not None else None

	def mark_exited(self, booking_id: str, exited_at: str) -> dict[str, Any] | None:
		with self._connection() as connection:
			connection.execute(
				"UPDATE bookings SET exited_at = ? WHERE booking_id = ?",
				(exited_at, booking_id),
			)
			row = connection.execute(
				"SELECT * FROM bookings WHERE booking_id = ?",
				(booking_id,),
			).fetchone()
			return dict(row) if row is not None else None
