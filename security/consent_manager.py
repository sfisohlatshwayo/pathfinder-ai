"""Consent management.

A small, in-memory consent store that gates privacy-sensitive features (e.g.
analyzing a GitHub profile, using location to find scholarships, contacting the
user). Swap the backing store for a database in production; the public API is
designed to stay the same.
"""

from dataclasses import dataclass, field
from enum import Enum
from threading import Lock
from typing import Dict, Set


class ConsentScope(str, Enum):
    """The privacy-sensitive capabilities a user can consent to."""

    GITHUB_ANALYSIS = "github_analysis"
    LOCATION = "location"
    CONTACT = "contact"
    STORE_PROFILE = "store_profile"


# Scopes that must be explicitly granted before the related agent runs.
SENSITIVE_SCOPES: Set[ConsentScope] = {
    ConsentScope.GITHUB_ANALYSIS,
    ConsentScope.LOCATION,
    ConsentScope.CONTACT,
}


@dataclass
class _UserConsent:
    granted: Set[ConsentScope] = field(default_factory=set)


class ConsentManager:
    """Thread-safe, in-memory consent registry keyed by user id."""

    def __init__(self) -> None:
        self._store: Dict[str, _UserConsent] = {}
        self._lock = Lock()

    def grant(self, user_id: str, scope: ConsentScope) -> None:
        with self._lock:
            self._store.setdefault(user_id, _UserConsent()).granted.add(ConsentScope(scope))

    def revoke(self, user_id: str, scope: ConsentScope) -> None:
        with self._lock:
            uc = self._store.get(user_id)
            if uc:
                uc.granted.discard(ConsentScope(scope))

    def has_consent(self, user_id: str, scope: ConsentScope) -> bool:
        with self._lock:
            uc = self._store.get(user_id)
            return bool(uc and ConsentScope(scope) in uc.granted)

    def granted_scopes(self, user_id: str) -> Set[ConsentScope]:
        with self._lock:
            uc = self._store.get(user_id)
            return set(uc.granted) if uc else set()

    def require(self, user_id: str, scope: ConsentScope) -> None:
        """Raise :class:`ConsentError` if the user has not granted ``scope``."""
        if not self.has_consent(user_id, scope):
            raise ConsentError(user_id, ConsentScope(scope))


class ConsentError(PermissionError):
    """Raised when an action requires a consent the user has not granted."""

    def __init__(self, user_id: str, scope: ConsentScope) -> None:
        self.user_id = user_id
        self.scope = scope
        super().__init__(
            f"User '{user_id}' has not granted consent for '{scope.value}'."
        )


# Process-wide default instance for convenience.
consent_manager = ConsentManager()
