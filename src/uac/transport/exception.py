class TransportError(Exception):
    """Base Transport Error"""
    pass


class TransportConnectionError(TransportError):
    """Connection Error"""
    pass


class TransportRequestError(TransportError):
    """Request Error"""
    pass
