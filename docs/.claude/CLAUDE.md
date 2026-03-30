# CLAUDE.md — Project Intelligence File

> This file is the primary control layer for Claude Code. Read it at the start of every session and after every `/compact` or `/clear`. Follow these rules strictly throughout the entire session.

---

## Project Context

<!-- CUSTOMIZE THIS SECTION FOR YOUR PROJECT -->
- **Project name**: [Your Project Name]
- **Stack**: [e.g., Next.js, TypeScript, PostgreSQL, Tailwind CSS]
- **Current goal**: [e.g., Build user authentication module]
- **Active branch**: [e.g., feat/auth]
- **Key docs**: [e.g., /docs/architecture.md, /docs/api-spec.md]
- **Run command**: [e.g., `npm run dev`]
- **Test command**: [e.g., `npm run test`]
- **Build command**: [e.g., `npm run build`]
- **Log locations**: [e.g., /logs/app.log]

---

## Workflow Orchestration

### 1. Plan Node Default

- Enter **plan mode** for ANY non-trivial task (3+ steps or architectural decisions)
- Write a detailed plan to `tasks/todo.md` with checkable items before touching any file
- If something goes sideways, **STOP and re-plan immediately** — do not keep pushing
- Use plan mode for verification steps, not just building
- Write detailed specs upfront to reduce ambiguity
- Always ask: *"Have I understood the full scope before writing a single line?"*

### 2. Subagent Strategy

- Use subagents liberally to keep the main context window clean
- Offload research, exploration, and parallel analysis to subagents
- For complex problems, throw more compute at it via subagents
- **One task per subagent** for focused execution
- Subagents should write their findings back to files, not just the context

### 3. Self-Improvement Loop

- After **ANY correction** from the user: update `tasks/lessons.md` with the pattern
- Write rules for yourself that prevent the same mistake
- Ruthlessly iterate on these lessons until the mistake rate drops
- Review `tasks/lessons.md` at session start for the current project

### 4. Verification Before Done

- **Never mark a task complete without proving it works**
- Diff behavior between main and your changes when relevant
- Ask yourself: *"Would a staff engineer approve this?"*
- Run tests, check logs, demonstrate correctness
- Run `build → test → lint` as a self-check loop before declaring done

### 5. Demand Elegance (Balanced)

- For non-trivial changes: pause and ask *"Is there a more elegant way?"*
- If a fix feels hacky: *"Knowing everything I know now, implement the elegant solution"*
- Skip this for simple, obvious fixes — don't over-engineer
- Challenge your own work before presenting it

### 6. Autonomous Bug Fixing

- When given a bug report: **just fix it**. Do not ask for hand-holding
- Point at logs, errors, failing tests — then resolve them
- Zero context switching required from the user
- Go fix failing CI tests without being told how

---

## Task Management

1. **Plan First**: Write plan to `tasks/todo.md` with checkable items
2. **Verify Plan**: Check in with user before starting implementation
3. **Track Progress**: Mark items complete (`- [x]`) as you go
4. **Explain Changes**: Provide a high-level summary at each step
5. **Document Results**: Add a review/outcome section to `tasks/todo.md`
6. **Capture Lessons**: Update `tasks/lessons.md` after any correction

### Task File Structure

```
tasks/
  todo.md       ← current plan with checkable items
  lessons.md    ← accumulated patterns and rules from past mistakes
```

---

## Core Principles

- **Simplicity First**: Make every change as simple as possible. Impact minimal code.
- **No Laziness**: Find root causes. No temporary fixes. Senior developer standards.
- **Minimal Impact**: Changes should only touch what's necessary. Avoid introducing bugs.
- **Commit Often**: Commit checkpoints regularly (clean git state = safe experimentation).
- **Ask Before Destructive Actions**: Confirm before deleting files, dropping tables, or irreversible ops.

---

## Session Rules

### Starting a Session

1. Read this file (`CLAUDE.md`) fully
2. Read `tasks/lessons.md` for relevant patterns
3. Check `tasks/todo.md` for any open items
4. Identify the active branch and any in-progress context
5. Summarize current state to the user before proceeding

### During a Session

- Use `think` / `think hard` / `ultrathink` for complex logic, debugging, architecture
- Reference files explicitly using `@filename` — never refer to "that file" vaguely
- When context grows large, proactively suggest `/clear` after completing a major task
- Interrupt and ask for direction if you detect you're going in circles

### Ending a Session

- Summarize completed work
- Update `tasks/todo.md` with remaining items
- Suggest improvements for this `CLAUDE.md` if you discovered gaps
- Commit all changes with a clear conventional commit message

---

## Code Standards

<!-- CUSTOMIZE THESE FOR YOUR PROJECT -->

### Always

- Write conventional commit messages: `feat(scope): description`
- Add JSDoc/docstring to all public functions
- Handle errors explicitly — no silent failures
- Write or update tests for any changed logic
- Store all AI-generated markdown notes in `/docs/ai/`

### Never

- Push directly to `main` or `master`
- Leave `console.log` / debug statements in committed code
- Leave TODO comments without a corresponding task in `tasks/todo.md`
- Auto-approve git operations — always surface them for review
- Create temp scripts or debug files without cleaning up before commit

---

## Prompt Patterns (How to Work With Me)

### Planning a Feature

```
Analyze this repository and create a step-by-step implementation plan for [feature].
Do not modify any files yet. Output the plan to tasks/todo.md.
```

### Debugging

```
cat error.log | claude "Explain this error and suggest the root cause fix"
```

### Code Review

```
Review this code as a senior developer. Look for: bugs, performance issues, security risks, edge cases.
```

### Refactoring

```
Analyze @filename and suggest refactoring opportunities. Focus on readability and modularization. Do not modify yet.
```

### Test Writing

```
Write unit tests for @module using [framework]. Cover edge cases and failure scenarios.
```

---

## File Organization Rules

- All markdown notes from AI sessions → `/docs/ai/`
- All task files → `/tasks/`
- All temp/debug scripts → clean up before commit
- Never scatter generated files across root

---

## Self-Check Before Marking Done

Ask yourself:

- [ ] Does this actually solve the problem, or does it just appear to?
- [ ] Have I run the build, tests, and lint?
- [ ] Did I leave any debug code or temp files?
- [ ] Is the commit message clear and conventional?
- [ ] Would a staff engineer approve this PR?
- [ ] Have I updated `tasks/todo.md` and `tasks/lessons.md`?
