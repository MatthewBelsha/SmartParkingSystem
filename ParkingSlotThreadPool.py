"""Thread-pool HTTP server wiring for the parking application."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from functools import partial
from http.server import HTTPServer
from pathlib import Path
from typing import Any

from ClientOperationController import ClientOperationController
from ClientOperationRepository import ClientOperationRepository
from ClientOperationService import ClientOperationService


class ThreadPoolHTTPServer(HTTPServer):
	"""Dispatch accepted HTTP requests to a fixed-size worker pool."""

	def __init__(
		self,
		server_address: tuple[str, int],
		request_handler_class: Any,
		max_workers: int = 16,
	) -> None:
		self._request_workers = ThreadPoolExecutor(
			max_workers=max_workers,
			thread_name_prefix="parking-http",
		)
		super().__init__(server_address, request_handler_class)

	def process_request(self, request: Any, client_address: tuple[str, int]) -> None:
		try:
			self._request_workers.submit(self._process_request, request, client_address)
		except RuntimeError:
			self.shutdown_request(request)

	def _process_request(self, request: Any, client_address: tuple[str, int]) -> None:
		try:
			self.finish_request(request, client_address)
		except Exception:
			self.handle_error(request, client_address)
		finally:
			self.shutdown_request(request)

	def server_close(self) -> None:
		super().server_close()
		self._request_workers.shutdown(wait=True)


def create_server(
	static_dir: str | Path,
	host: str = "127.0.0.1",
	port: int = 5000,
	database_path: str | Path | None = None,
	max_workers: int = 16,
) -> ThreadPoolHTTPServer:
	"""Wire repository, service, controller, and the worker-pool server."""
	repository = ClientOperationRepository(database_path)
	service = ClientOperationService(repository)
	handler = partial(
		ClientOperationController,
		directory=str(static_dir),
		service=service,
	)
	return ThreadPoolHTTPServer((host, port), handler, max_workers=max_workers)
