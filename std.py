#! /usr/bin/env python

import argparse
import logging
import os

from shard import Shard, Resource

# Global logger for module
logger = logging.getLogger("sharder")
logger.addHandler(logging.NullHandler())

def main():
    parser = argparse.ArgumentParser(description='Manipulate shards on disk')
    group = parser.add_mutually_exclusive_group()
    group.add_argument("-c", "--copy", action="store_true", help='Copy shard on disk')
    group.add_argument("-r", "--remove", action="store_true", help='Remove shard from ssh if it is not needed for other services')

    parser.add_argument('shardpath', metavar='SHARD', type=str, help='Path to shard')
    parser.add_argument('-l', '--lockdir', metavar='DIR', type=str, help='Directory for placing lock files', default='/tmp')
    parser.add_argument('-s', '--ssddir', metavar='DIR', type=str, help='Mountpoint of disk', default='/ssd')
    parser.add_argument('-i', '--id', metavar='NAME', type=str, help='Unique id of service', required=True)

    args = parser.parse_args()

    shardname = os.path.basename(args.shardpath)
    shard = Shard(args.shardpath)
    ssdshard = Shard(os.path.join(args.ssddir, shardname))
    resource = Resource(args.id, "%s.lock" % shardname, args.lockdir)

    if args.copy:
        resource.lock()
        if not os.path.exists(os.path.join(args.ssddir, shardname)):
            logging.info("Starting copy shard %s to ssd" % shardname )
            shard.copy(args.ssddir)
        else:
            logging.info("Shard %s is already on ssd" % shardname)
        resource.unlock()
    elif args.remove:
        resource.lock()
        workers = resource.workers()
        if len(workers) == 1:
            logging.info("I am last user. Removing shard %s from args.ssddir" % shardname)
            ssdshard.remove()
        else:
            logging.info("Some services need shard: %s Do nothing." % shardname)
        resource.free()
    else:
        logging.error("Specify at least one operation")


if __name__ == '__main__':
    logging.basicConfig(level=logging.DEBUG)
    main()
