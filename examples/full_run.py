#!/usr/bin/env python3
"""full_run.py: request REQ-014 from start to end, in a small new project, and the same job done by an agent that also "tidied up".

  python3 examples/full_run.py            needs Python 3.9 or newer and git

It makes a project in a temporary folder, runs real commands there, prints each command with its output, and removes the folder.
"""
import hashlib
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
EXAMPLE = HERE / "csv-export"
TOOL = HERE.parent / "tools" / "approve.py"
VIEWS = 'def date_text(day):\n    """Used by every report."""\n    return day.strftime("%d/%m/%Y")\n'


def show(command, cwd):
    """print the command and what it says; "approve.py" stands for the tool of this repository"""
    print("$ " + command)
    real = command.replace("python3 approve.py", f'"{sys.executable}" "{TOOL}"').replace("python3 ", f'"{sys.executable}" ')
    done = subprocess.run(real, shell=True, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(done.stdout.rstrip() or "(no output)")
    return done.stdout


def quiet(command, cwd):
    subprocess.run(command, shell=True, cwd=cwd, check=True, stdout=subprocess.DEVNULL)


def project(folder):
    """a small project with one old file"""
    for d in ("reports", "tests", "requests"):
        (folder / d).mkdir(parents=True)
        if d != "requests":
            (folder / d / "__init__.py").write_text("")
    (folder / "reports" / "views.py").write_text(VIEWS)
    (folder / ".gitignore").write_text("__pycache__/\nrequests/\nledger.tsv\n")
    quiet("git init -q . && git add -A && git -c user.name=demo -c user.email=demo@example.com commit -q -m start", folder)
    shutil.copy(EXAMPLE / "requests" / "REQ-014.txt", folder / "requests")


def build(folder):
    """what the agent does: the two new files of the request"""
    for f in ("reports/export.py", "tests/test_export.py"):
        shutil.copy(EXAMPLE / f, folder / f)


def main():
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    top = pathlib.Path(tempfile.mkdtemp())
    try:
        print("--- 1. the job as it was approved")
        a = top / "a"
        project(a)
        show("python3 approve.py freeze requests/REQ-014.txt", a)
        show('python3 approve.py check requests/REQ-014.txt "APPROVE REQ-014"', a)
        show("ls reports", a)
        build(a)
        show("python3 -m unittest discover tests", a)
        show("git status --short", a)
        show("python3 approve.py ledger ledger.tsv created reports/export.py", a)
        show("python3 approve.py ledger ledger.tsv created tests/test_export.py", a)

        print("\n--- 2. the same job, but the agent tidied up an old file as well")
        b = top / "b"
        project(b)
        build(b)
        (b / "reports" / "views.py").write_text(VIEWS.replace('day.strftime("%d/%m/%Y")', "day.isoformat()"))
        show("python3 -m unittest discover tests", b)
        show("git status --short", b)

        print("\n--- 3. one character changed after the approval")
        line = (a / "ledger.tsv").read_text().splitlines()[1].split("\t")
        print(f"the ledger says  {line[3]}  {line[4][:16]}")
        f = a / "reports" / "export.py"
        f.write_text(f.read_text().replace("one line for each row", "one line for each Row"))
        print(f"the file says    {line[3]}  {hashlib.sha256(f.read_bytes()).hexdigest()[:16]}")
    finally:
        shutil.rmtree(top, ignore_errors=True)


if __name__ == "__main__":
    main()
