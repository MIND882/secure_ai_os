class SecureAIError(Exception):
    """Base class for all Secure AI SDK errors"""

    def __init__(self, message: str, code: str | None = None):
        super().__init__(message)
        self.code = code


class AuthError(SecureAIError):
    """Authentication / authorization failed"""


class PolicyDenied(SecureAIError):
    """Request denied by policy engine"""


class SandboxError(SecureAIError):
    """Execution failed inside sandbox"""


class NetworkError(SecureAIError):
    """Core API unreachable or timeout"""
