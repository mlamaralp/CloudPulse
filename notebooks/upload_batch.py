"""
upload_batch.py
----------------
Simulates incremental file arrival by copying the next batch file from the
local data folder into the Databricks Bronze volume.

Run inside a Databricks notebook cell like this:

    %run ./upload_batch

Or import and call upload_next_batch() manually.

The script keeps track of which batch was last uploaded using a small state
file (last_batch.txt) in the same directory as the data.
"""

import os

# Adjust these two paths to match where you placed the sample data and what
# the batch files are named.
DATA_DIR    = "/Workspace/Users/you@example.com/cloudpulse/data/"
BRONZE_PATH = "/Volumes/main/cloudpulse/bronze/requests/"
STATE_FILE  = DATA_DIR + "last_batch.txt"

# List of batch files in the order they should be uploaded. Each one was
# extracted from a different log file in the loghub OpenStack dataset and
# its timestamps were shifted so the three batches land on three
# consecutive days (see README for details).
BATCHES = [
    "cloudpulse_batch1_seed.csv",
    "cloudpulse_batch2_normal.csv",
    "cloudpulse_batch3_incident.csv",
]


def upload_next_batch():
    # Figure out where we left off.
    if os.path.exists(STATE_FILE.replace("/Workspace", "/local_disk0")):
        with open(STATE_FILE.replace("/Workspace", "/local_disk0")) as f:
            last = int(f.read().strip())
    else:
        last = -1

    next_idx = last + 1

    if next_idx >= len(BATCHES):
        print("All batches have already been uploaded. Nothing to do.")
        return

    batch = BATCHES[next_idx]
    src = DATA_DIR + batch
    dst = BRONZE_PATH + batch

    print(f"Uploading batch {next_idx + 1}/{len(BATCHES)}: {batch}")
    dbutils.fs.cp(f"file:{src}", dst)
    print(f"Done. File available at: {dst}")

    # Save progress so the next call picks up from here.
    with open(STATE_FILE.replace("/Workspace", "/local_disk0"), "w") as f:
        f.write(str(next_idx))


# Run immediately when this script is executed.
upload_next_batch()
