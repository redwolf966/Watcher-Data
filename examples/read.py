"""Run python3 examples/read.py data/netflix/current/titles.jsonl [WORK_ID]."""
import json
import sys

wanted = sys.argv[2] if len(sys.argv) > 2 else None
with open(sys.argv[1], encoding="utf-8") as stream:
    for line in stream:
        row = json.loads(line)
        if wanted is None or row["id"] == wanted:
            print(row["id"], row["titles"], row["year"])
            for season in row["seasons"]:
                for episode in season["episodes"]:
                    print(row["id"], season["id"], season["number"], episode["id"], episode["n"])
            break
