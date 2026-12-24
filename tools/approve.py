#!/usr/bin/env python3
"""approve.py: make an approval point at one exact text.

  approve.py freeze FILE               write FILE.sha256
  approve.py check  FILE "REPLY"       exit 0 only when REPLY is exactly "APPROVE <ID>" and FILE has not changed
  approve.py ledger LEDGER EFFECT FILE add one line: number, time (UTC), effect, file, SHA-256 of the file

The ID is taken from the first line of FILE that starts with REQUEST, for example "REQUEST REQ-014".
"""
import datetime
import hashlib
import os
import re
import sys


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def request_id(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"REQUEST\s+(\S+)\s*$", line)
            if m:
                return m.group(1)
    raise ValueError("no line 'REQUEST <ID>' in " + path)


def freeze(path):
    lock = path + ".sha256"
    request_id(path)
    if os.path.exists(lock):
        with open(lock, encoding="utf-8") as f:
            if f.read().split()[0] == sha256(path):
                print("already frozen, unchanged")
                return 0
        print("STOP: frozen before, and the file has changed. Give the new text a new ID.")
        return 1
    with open(lock, "x", encoding="utf-8") as f:
        f.write(f"{sha256(path)}  {os.path.basename(path)}\n")
    print(f"frozen {request_id(path)}  {sha256(path)}")
    return 0


def check(path, reply):
    wanted = f"APPROVE {request_id(path)}"
    if reply.strip() != wanted:
        print(f'STOP: "{reply.strip()}" approves nothing. The exact line is: {wanted}')
        return 1
    lock = path + ".sha256"
    if not os.path.exists(lock):
        print("STOP: the request was never frozen, so nobody knows which text was approved.")
        return 1
    with open(lock, encoding="utf-8") as f:
        frozen = f.read().split()[0]
    if frozen != sha256(path):
        print("STOP: the request changed after it was frozen. The approval is void.")
        return 1
    print(f"GO: {request_id(path)}, exactly as frozen {frozen[:16]}")
    return 0


def ledger(book, effect, path):
    n = 1
    if os.path.exists(book):
        with open(book, encoding="utf-8") as f:
            n = max(1, sum(1 for line in f if line.strip()))
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
    with open(book, "a", encoding="utf-8") as f:
        if n == 1 and f.tell() == 0:
            f.write("n\ttime_utc\teffect\tfile\tsha256\n")
        f.write(f"{n}\t{now}\t{effect}\t{path}\t{sha256(path)}\n")
    print(f"ledger line {n}: {effect} {path}")
    return 0


def main(argv):
    try:
        if len(argv) == 2 and argv[0] == "freeze":
            return freeze(argv[1])
        if len(argv) == 3 and argv[0] == "check":
            return check(argv[1], argv[2])
        if len(argv) == 4 and argv[0] == "ledger":
            return ledger(argv[1], argv[2], argv[3])
    except (OSError, ValueError, IndexError) as e:
        print(f"STOP: {e}")
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
