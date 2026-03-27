#!/usr/bin/python

#
# Copy/delete shard to/from disk with simple script.
# Use file locking on critical actions.
# See README.md for details.

import os
import shutil

from errors import LockFatalException
from lock import FileLock


class Resource():
    """Shared resource representation. File based locks placed in lockdir"""
    def __init__(self, worker_id, res_id, lockdir):
        if '\n' in worker_id:
            raise LockFatalException("Worker id has \\n - prohibited")
        self.worker_id = worker_id
        self.filelock = FileLock(os.path.join(lockdir,res_id))

    def lock(self):
        """Acquire lock for resource and add to worker list. Resource is shared, but workers list can not be changed"""
        self.filelock.lock()
        f = self.filelock.get_file()
        workers = [l for l in f.read().split('\n') if l]
        if self.worker_id not in workers:
            workers.append(self.worker_id)
            f.truncate(0)
            f.write('\n'.join(workers))

    def workers(self):
        """Return list of workers that used resource"""
        self.filelock.lock()
        f = self.filelock.get_file()
        workers = [l for l in f.read().split('\n') if l]
        return workers

    def free(self):
        self.filelock.lock()
        f = self.filelock.get_file()
        workers = [l for l in f.read().split('\n') if l]
        if self.worker_id in workers:
            workers.remove(self.worker_id)
            f.truncate(0)
            f.write('\n'.join(workers))
        if not workers:
            delete = True
        else:
            delete = False
        self.filelock.unlock(delete)

    def unlock(self):
        self.filelock.unlock()


# Class for manipulation with shards.
# Now it is very simple, but can be improved.
class Shard():
    """Shard representation. Implementation is limited,
       but can be usefully in future"""
    def __init__(self, path):
        self.path = os.path.abspath(path)
        self.name = os.path.basename(self.path)

    def copy(self, dest):
        """Copy shard to new directory"""
        shutil.copytree(self.path, os.path.join(dest, self.name))

    def remove(self):
        """Remove shard"""
        if not os.path.isdir(self.path):
            return
        shutil.rmtree(self.path)


