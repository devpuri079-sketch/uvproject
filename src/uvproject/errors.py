"""Application and persistence exceptions shared across layers."""


class BusinessRuleError(ValueError):
    """Raised when an input violates an operational rule."""


class ConfigurationError(ValueError):
    """Raised when the external configuration cannot be loaded."""


class ArchiveError(OSError):
    """Raised when an archive cannot be written."""
