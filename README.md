# sharder

Simple tool to copy / remove shard to / from disk.

## use cases:

1. Spin up instance on the host
2. As part of service activation/start process need to copy shard on the disk

...

1. Stop service on the host
2. As part of service deactivation/stop process need to remove shard from the disk

**NOTE**: Every shard can belong a multiple instances.

## how to use
```
usage: std.py [-h] [-c | -r] [-l DIR] [-s DIR] -i NAME SHARD

Manipulate shards on disk

positional arguments:
  SHARD                 Path to shard

optional arguments:
  -h, --help            show this help message and exit
  -c, --copy            Copy shard on disk
  -r, --remove          Remove shard from disk if it is not needed for other
                        instances
  -l DIR, --lockdir DIR
                        Directory for placing lock files
  -s DIR, --ssddir DIR  Mountpoint of ssd disk
  -i NAME, --id NAME    Unique id of service
```

#### Additional info


## examples

#### copy shard to disk
```
./std.py -c -l tests/ -s tests/ssd -i instance1 tests/shard1                                                                           Py sharder
INFO:sharder:Lock on file /Users/alexgaas/Desktop/projects/sharder/tests/shard1.lock acquired
INFO:root:Starting copy shard shard1 to ssd
INFO:sharder:Lock on file /Users/alexgaas/Desktop/projects/sharder/tests/shard1.lock released
```
validate _instance1_ acquired by _shard1.lock_:
```
cat tests/shard1.lock                                                                                                                   Py sharder
instance1
```

#### other instance copies shard on the disk
```
./std.py -c -l tests/ -s tests/ssd -i instance2 tests/shard1                                                                           Py sharder
INFO:sharder:Lock on file /Users/alexgaas/Desktop/projects/sharder/tests/shard1.lock acquired
INFO:root:Shard shard1 is already on ssd
INFO:sharder:Lock on file /Users/alexgaas/Desktop/projects/sharder/tests/shard1.lock released
```
validate _instance2_ acquired by _shard1.lock_:
```
cat tests/shard1.lock                                                                                                                   Py sharder
instance1
instance2
```
As you may see copying is not happening but new instance is added into _shard1.lock_.

#### first instance removes shard from disk
```
./std.py -r -l tests/ -s tests/ssd -i instance1 tests/shard1                                                                           Py sharder
INFO:sharder:Lock on file /Users/alexgaas/Desktop/projects/sharder/tests/shard1.lock acquired
INFO:root:Some services need shard: shard1 Do nothing.
INFO:sharder:Lock on file /Users/alexgaas/Desktop/projects/sharder/tests/shard1.lock released
```
Shard still exists since it appears it required for an instance2:
```
cat tests/shard1.lock                                                                                                                   Py sharder
instance2      
```

#### Second instance removes shard from disk
```
./std.py -r -l tests/ -s tests/ssd -i instance2 tests/shard1                                                                           Py sharder
INFO:sharder:Lock on file /Users/alexgaas/Desktop/projects/sharder/tests/shard1.lock acquired
INFO:root:I am last user. Removing shard shard1 from args.ssddir
INFO:sharder:Lock on file /Users/alexgaas/Desktop/projects/sharder/tests/shard1.lock released
```
Shard lock file and shard lock folder is removed since both no longer needed. 

## notes
to work within _sts_ script you need to know:

1. Folder for the lock file (also in that lock file will be placed instances whom required the shard). _Option_ **-l**.
2. Folder to copy shard. _Option_ **-s**.
3. Path to shard. Passes without option as parameter. Path should not have a back slash on the end ("/").
4. Instance Id. Any unique (across all instances) string / number. _Option_ **-i**.
5. To registry instance id as shard user is used file _shardname.lock_ in the folder _lockdir_.