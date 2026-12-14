"""HTTP request controller for customer parking APIs."""

from __future__ import annotations

import json
from http.server import SimpleHTTPRequestHandler
from typing import Any
from urllib.parse import urlsplit

from ClientOperationService import ApiError, ClientOperationService


class ClientOperationController(SimpleHTTPRequestHandler):
	"""Route HTTP requests and translate service results to JSON responses."""

	max_request_bytes = 16_384

	def __init__(
		self,
		*args: Any,
		directory: str,
		service: ClientOperationService,
		**kwargs: Any,
	) -> None:
		self.service = service
		super().__init__(*args, directory=directory, **kwargs)

	def _send_json(self, status_code: int, payload: dict[str, Any]) -> None:
		body = json.dumps(payload).encode("utf-8")
		self.send_response(status_code)
		self.send_header("Content-Type", "application/json; charset=utf-8")
		self.send_header("Content-Length", str(len(body)))
		self.send_header("Cache-Control", "no-store")
		self.end_headers()
		self.wfile.write(body)

	def _read_json(self) -> dict[str, Any]:
		try:
			length = int(self.headers.get("Content-Length", "0"))
		except ValueError as error:
			raise ApiError(400, "Invalid Content-Length header.") from error
		if length <= 0:
			raise ApiError(400, "A JSON request body is required.")
		if length > self.max_request_bytes:
			raise ApiError(413, "Request body is too large.")
		try:
			payload = json.loads(self.rfile.read(length))
		except (json.JSONDecodeError, UnicodeDecodeError) as error:
			raise ApiError(400, "Request body must contain valid JSON.") from error
		if not isinstance(payload, dict):
			raise ApiError(400, "Request body must be a JSON object.")
		return payload

	def _access_token(self) -> str:
		authorization = self.headers.get("Authorization", "")
		scheme, separator, token = authorization.partition(" ")
		if not separator or scheme.lower() != "bearer":
			return ""
		return token.strip()

	def _api_error(self, error: ApiError) -> None:
		self._send_json(error.status_code, {"error": error.message})

	def do_GET(self) -> None:
		path = urlsplit(self.path).path
		parts = path.strip("/").split("/")
		if path.startswith("/api/"):
			if len(parts) == 4 and parts[0:2] == ["api", "registrations"] and parts[3] == "countdown":
				try:
					result = self.service.countdown(parts[2], self._access_token())
					self._send_json(200, result)
				except ApiError as error:
					self._api_error(error)
				except Exception:
					self.log_error("Unexpected countdown API failure")
					self._send_json(500, {"error": "An unexpected server error occurred."})
				return
			self._send_json(404, {"error": "API endpoint was not found."})
			return
		super().do_GET()

	def do_POST(self) -> None:
		path = urlsplit(self.path).path
		parts = path.strip("/").split("/")
		try:
			if parts == ["api", "registrations"]:
				self._send_json(201, self.service.register(self._read_json()))
				return
			if len(parts) == 4 and parts[0:2] == ["api", "registrations"]:
				booking_id, operation = parts[2], parts[3]
				token = self._access_token()
				if operation == "continue":
					result = self.service.continue_booking(booking_id, token)
				elif operation == "exit":
					result = self.service.exit_parking(booking_id, token)
				else:
					self._send_json(404, {"error": "API endpoint was not found."})
					return
				self._send_json(200, result)
				return
			if path.startswith("/api/"):
				self._send_json(404, {"error": "API endpoint was not found."})
				return
			self._send_json(404, {"error": "Endpoint was not found."})
		except ApiError as error:
			self._api_error(error)
		except Exception:
			self.log_error("Unexpected API failure")
			self._send_json(500, {"error": "An unexpected server error occurred."})
