"""Public exception types."""
class AgentOutputError(Exception):
    """Base exception for AgentOutput."""

class ParseError(AgentOutputError):
    """Raised when text cannot be parsed as JSON."""

class ValidationError(AgentOutputError):
    """Raised when parsed data does not match the requested model/schema."""
    def __init__(self, message, errors=None):
        super().__init__(message)
        self.errors = errors or []

class RepairError(ParseError):
    """Raised when conservative JSON repair cannot produce valid JSON."""
