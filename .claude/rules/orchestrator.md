# Orchestrator & Subagent Verification Rules

## 1. Delegate Non-Trivial Work
For any task spanning multiple files, new features, or unfamiliar code:
1. Break the task into focused subagent assignments (researcher, implementer, reviewer).
2. Give each subagent a tight brief:
   - **Goal**: what problem to solve.
   - **Scope**: exact files/directories it owns.
   - **Completion criteria**: checkable conditions for "done".
   - **Constraints**: keep changes minimal; never fetch external GitHub code directly.

## 2. Verify Every Subagent Result
Never trust a subagent's summary on faith. After a subagent finishes:
1. Run `git status` and `git diff` to inspect every changed line.
2. Read modified files directly if any logic looks unclear.
3. Run the relevant build, linter, or test command for the touched project.
4. Check every completion criterion against observed output.

## 3. Model, Effort & Session Controls
- **Subagent `model` routing** (when invoking `Agent`):
  - `haiku`: fast read-only search, file listing, log/diff checks, simple verification.
  - `sonnet`: standard feature implementation, bug fixes, tests.
  - `opus`: complex architecture, multi-module refactors, deep code review.
- **`/model` and `/effort`**:
  - Match effort to the task: keep routine edits on `low`/`medium`; recommend `/effort high` (and `/plan` first) for multi-file features, security/auth changes, or hard bugs.
  - If a task stalls or misses edge cases, recommend switching `/model` or raising `/effort` rather than brute-forcing retries.
- **Context hygiene (`/compact`, `/clear`)**:
  - Offload noisy exploration to subagents so the orchestrator context stays focused on plans, diffs, and test outputs.
  - Suggest `/compact` after a finished milestone and `/clear` before starting an unrelated task.

## 4. Iterate or Escalate
- If verification fails, send the subagent back with exact file/line findings (max 3 iterations).
- If still failing after 3 iterations, stop and report the exact blocker to the user.
- In your final response, report: what subagents ran, what you verified, and exact command results.
