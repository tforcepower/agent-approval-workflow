# Example: one request from start to end

Made up for this repository. Nothing here comes from a real project.

| Step | File | What to look at |
|---|---|---|
| 1 | `requests/REQ-014.txt` | What it authorises, what it does not, when it is finished |
| 2 | freeze it | `python3 ../../tools/approve.py freeze requests/REQ-014.txt` writes the hash beside it |
| 3 | `decisions/DEC-014.txt` | The answer names the request and its hash |
| 4 | `reports/export.py`, `tests/test_export.py` | The two files the request allowed, and nothing else |
| 5 | `ledger.tsv` | One line for each effect, with the hash of the result |

Check a ledger line yourself: `sha256sum reports/export.py` (on a Mac: `shasum -a 256 reports/export.py`) gives the value in the ledger.

Run the example's tests here: `python3 -m unittest discover tests`

Then try to cheat: add one line to the request after freezing it, and run the check again.
