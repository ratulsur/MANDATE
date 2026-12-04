class GatewayError(Exception):
    """Base class for gateway errors."""


class UnknownNode(GatewayError):
    """The node has no route in llm-routes.yaml."""


class PolicyViolation(GatewayError):
    """A call broke the routing policy (e.g. public content sent to OpenAI). Logged as a security event."""


class CapExceeded(GatewayError):
    """The call would exceed a spend cap. The run stops and asks a human."""

    def __init__(self, scope: str, limit: float, projected: float):
        self.scope, self.limit, self.projected = scope, limit, projected
        super().__init__(f"{scope} cap ${limit:.2f} would be exceeded (projected ${projected:.4f})")


class ProviderRefusal(GatewayError):
    """The model declined the request (stop_reason 'refusal'), after any fallback."""

    def __init__(self, category: str | None, explanation: str | None = None):
        self.category, self.explanation = category, explanation
        super().__init__(f"model refused (category={category})")
