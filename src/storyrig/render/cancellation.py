class RenderCancelledError(RuntimeError):
    """Raised when a render job receives a cooperative cancellation request."""


def raise_if_cancelled(cancel_check):
    if cancel_check is not None and cancel_check():
        raise RenderCancelledError("Render job cancellation requested.")
