import time
import threading

from collections import deque
from contextlib import contextmanager
from fastapi import HTTPException


CLIENT_LIMIT = 10
GLOBAL_LIMIT = 60
WINDOW_SECONDS = 60
MAX_CONCURRENT = 3


class SearchRateLimiter:

    def __init__(self):
        self.lock = threading.Lock()
        self.clients = {}
        self.global_requests = deque()

        self.concurrent = threading.BoundedSemaphore(
            MAX_CONCURRENT
        )

    def check(self, client_id):

        now = time.monotonic()
        cutoff = now - WINDOW_SECONDS

        with self.lock:

            while (
                self.global_requests
                and self.global_requests[0] <= cutoff
            ):
                self.global_requests.popleft()

            expired = []

            for key, requests in self.clients.items():

                while requests and requests[0] <= cutoff:
                    requests.popleft()

                if not requests:
                    expired.append(key)

            for key in expired:
                del self.clients[key]

            if len(self.global_requests) >= GLOBAL_LIMIT:
                raise HTTPException(
                    status_code=429,
                    detail="Service rate limit reached.",
                    headers={"Retry-After": "60"}
                )

            requests = self.clients.setdefault(
                client_id,
                deque()
            )

            if len(requests) >= CLIENT_LIMIT:
                raise HTTPException(
                    status_code=429,
                    detail="Too many searches. Try again shortly.",
                    headers={"Retry-After": "60"}
                )

            requests.append(now)
            self.global_requests.append(now)

    @contextmanager
    def protect(self, client_id):

        self.check(client_id)

        acquired = self.concurrent.acquire(
            blocking=False
        )

        if not acquired:
            raise HTTPException(
                status_code=429,
                detail="Service busy. Please try again.",
                headers={"Retry-After": "5"}
            )

        try:
            yield
        finally:
            self.concurrent.release()


search_limiter = SearchRateLimiter()
