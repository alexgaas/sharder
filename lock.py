import fcntl
import logging
import os

from errors import LockException

# Global logger for module
logger = logging.getLogger("sharder")
logger.addHandler(logging.NullHandler())

class FileLock():
    """Implement locking based on files."""
    def __init__(self, fname):
        self.fname = os.path.abspath(fname)
        self.locked = False

    def _try_lock(self, blocked=True):
        self.file = open(self.fname, "a+")

        if not blocked:
            try:
                fcntl.flock(self.file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except IOError as ex:
                self.file.close()
                if ex.errno == os.errno.EWOULDBLOCK:
                    # Lock already acquired
                    logger.info("Can not acquire lock in non blocking mode.")
                    raise LockException
                else:
                    raise ex
        else:
            fcntl.flock(self.file.fileno(), fcntl.LOCK_EX)

        # After acquiring flock we need to check if file exists and inode
        # of locked file is the same as inode of file on fs.
        # If not - lock is not valid.
        try:
            if os.stat(self.fname).st_ino != os.fstat(self.file.fileno()).st_ino:
                self.file.close()
                logger.info("Inode of file and file descriptor are not the same. Trying to lock on wrong file.")
                raise LockException
        except IOError as ex:
            self.file.close()
            if ex.errno == os.errno.ENOENT:
                logger.info("Lock file unavailable after flock")
                raise LockException
            else:
                raise ex

        logger.info("Lock on file %s acquired" % self.fname)

    def get_file(self):
        if self.locked:
            self.file.seek(0)
            return self.file
        return None

    def lock(self, blocked=True):
        """Acquire file lock"""
        if self.locked:
            return

        if blocked:
            while True:
                try:
                    self._try_lock(blocked)
                    break
                except LockException:
                    pass
                logger.info("Trying to acquire lock once again")
        else:
            self._try_lock(blocked)

        self.locked = True

    def unlock(self, delete=False):
        """Release the lock and optionally delete the  file"""
        if not self.locked:
            return

        if delete:
            os.unlink(self.fname)

        # lock is removed when fd closed
        self.file.close()
        logger.info("Lock on file %s released" % self.fname)