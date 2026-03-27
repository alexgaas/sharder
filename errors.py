class LockException(Exception):
    """ Exception when using locking. One can try to
        acquire lock once again."""
    pass


class LockFatalException(Exception):
    """Fatal error when using locking. It is not
       possible to use locking with current file"""
    pass