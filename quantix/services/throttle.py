"""Sign-in throttle kept in the database, so it survives restarts and is shared by every worker."""

from datetime import timedelta

from ..db import db_session
from ..models import LoginAttempt
from .common import now


class DbThrottle:
    """Locks a username for a short time after repeated failed sign-ins."""

    def __init__(
        self, max_attempts: int = 5, window: int = 300, lock: int = 60
    ) -> None:
        self._max, self._window, self._lock_for = max_attempts, window, lock

    def blocked_for(self, key: str) -> int:
        with db_session() as session:
            row = session.get(LoginAttempt, key)
            if row is None or row.locked_until is None:
                return 0
            remaining = (row.locked_until - now()).total_seconds()
        return int(remaining) + 1 if remaining > 0 else 0

    def record_failure(self, key: str) -> None:
        moment = now()
        with db_session() as session:
            row = session.get(LoginAttempt, key, with_for_update=True)
            if row is None or moment - row.window_start > timedelta(
                seconds=self._window
            ):
                row = LoginAttempt(key=key, failures=0, window_start=moment)
            row.failures += 1
            if row.failures >= self._max:
                row.locked_until = moment + timedelta(seconds=self._lock_for)
                row.failures, row.window_start = 0, moment
            session.merge(row)
            session.commit()

    def reset(self, key: str) -> None:
        with db_session() as session:
            if row := session.get(LoginAttempt, key):
                session.delete(row)
                session.commit()
