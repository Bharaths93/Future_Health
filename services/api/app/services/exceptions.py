"""Custom domain exceptions for Nawayah services."""

from typing import Optional


class NawayahException(Exception):
    """Base exception for Nawayah platform."""
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class ConsentRequiredError(NawayahException):
    """Raised when an operation is attempted without valid user consent."""
    def __init__(self, user_id: str, data_source: str, purpose: Optional[str] = None):
        msg = f"User '{user_id}' has not granted consent for data source '{data_source}'"
        if purpose:
            msg += f" (purpose: {purpose})"
        super().__init__(msg)
        self.user_id = user_id
        self.data_source = data_source
        self.purpose = purpose


class EntityNotFoundError(NawayahException):
    """Raised when an entity is not found."""
    def __init__(self, entity_name: str, identifier: str):
        super().__init__(f"{entity_name} '{identifier}' not found")
        self.entity_name = entity_name
        self.identifier = identifier


class InvalidStateTransitionError(NawayahException):
    """Raised when an invalid state transition is attempted."""
    def __init__(self, from_state: str, to_state: str, reason: str):
        super().__init__(f"Invalid state transition from {from_state} to {to_state}: {reason}")
        self.from_state = from_state
        self.to_state = to_state
