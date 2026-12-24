# agent-approval-workflow

Stop saying a bare "yes" to a coding agent. This is a small workflow, with templates and one tool, that makes every approval point at one exact text.

## The problem

Your coding agent stops and asks: shall I go ahead? You type "yes". Yes to what? The plan as it stood ten minutes ago? The extra file it mentioned in passing? The next step as well? A chat reply can be stretched. A frozen file cannot.

## The six parts

1. **The request is a file.** One request, one file, one ID. It says what it authorises, what it does not, and how anyone can tell that the step is finished. Then it is frozen: its SHA-256 is written down.
2. **Approval is an exact line.** `APPROVE REQ-014`. A bare yes, go or okay approves nothing. Before the agent acts, the file is hashed again. If it changed, the approval is void. One approval is good for one run.
3. **Review before you decide.** For anything risky, a reviewer that did not write the change reads the frozen files first.
4. **Your decision is a file too.** Written once, never edited. A change of mind is a new decision with a new name.
5. **Apply by a checked plan.** Every step is listed and checked before the first one runs. Each effect gets one line in a ledger.
6. **Not everything needs you.** Sort the work into three kinds, so that you still read the approvals that matter.

## Try it in one minute

Python 3.9 or newer, no other packages.

```
cd examples/csv-export
python3 ../../tools/approve.py freeze requests/REQ-014.txt
python3 ../../tools/approve.py check  requests/REQ-014.txt "yes"
python3 ../../tools/approve.py check  requests/REQ-014.txt "APPROVE REQ-014"
echo "Also authorises: change reports/views.py" >> requests/REQ-014.txt
python3 ../../tools/approve.py check  requests/REQ-014.txt "APPROVE REQ-014"
```

The first check refuses, because "yes" names nothing. The second one passes. The third one refuses, because the file changed after it was frozen. Exit code 0 means go, 1 means stop.

Restore the example with `git checkout requests/REQ-014.txt`.

## What is in this repository

| Path | What it is |
|---|---|
| `skills/agent-approval-workflow/SKILL.md` | The workflow as a skill for an AI assistant |
| `templates/` | Request, decision, plan and ledger, ready to copy |
| `tools/approve.py` | Freezes a request, checks an approval, writes ledger lines |
| `examples/csv-export/` | One small, made-up request, from start to end |
| `examples/full_run.py` | The same request run for real in a new temporary project, and what happens when an old file is changed as well (needs git) |
| `examples/weak-request.txt` | A weak request with three holes. Find them before you read the good one |
| `tests/` | Tests of the tool: `python3 -m unittest discover tests` |

## Install the skill

Copy `skills/agent-approval-workflow` into the skills directory your assistant reads. For Claude Code that is `~/.claude/skills/` for all your projects, or `.claude/skills/` inside one project.

## Limits

- It adds files and it adds minutes. Use it where a wrong step is expensive.
- It does not make a bad plan good. It makes sure that the plan that runs is the one you read.
- The tool stops an honest agent that follows it. It is not a security wall: whoever can write to the folder can also freeze a changed file again. For that, keep the first characters of the frozen hash in your own notes, where the agent cannot write, and compare them with the ones the tool prints.
- It is a pattern to adapt, not a standard.

## Where it comes from

The workflow comes from the day-to-day work of building a high-reliability system with AI coding agents. The templates and the example were written new for this repository.

## Licence

MIT. See [LICENSE](LICENSE).
