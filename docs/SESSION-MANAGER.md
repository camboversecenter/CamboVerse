# Session manager

How one Claude Code cloud session (the **manager**) splits CamboVerse work across
other sessions (the **workers**). The person gives tasks to the manager only.

## What the manager does

1. **Take the task.** Ask only when the answer changes what gets built.
2. **Split it.** One worker per independent piece. Small tasks, and pieces that
   edit the same files, stay together in one session.
3. **Start workers** with `create_session`: this repository, a clear title, the
   tag `camboverse-worker`, its own `outcome_branch`, and the brief below. Run at
   most 3 at a time unless the person asks for more.
4. **Follow up.** Read `get_session` / `list_events`, answer questions with
   `send_message`, and pass on to the person anything only they can decide.
5. **Check the result.** Fetch the branch, read the diff and run the checks. A
   worker saying "done" is not proof.
6. **Report** what was done, its branch, what was checked and what was not.

The manager asks the person before it opens a pull request, merges, deploys,
deletes a branch or archives a session.

## Branches

- One branch per worker: `claude/task-<short-name>`, started from `main`.
- A worker pushes only to its own branch. This replaces the working branch named
  in `AGENTS.md` for worker sessions.
- These shared files collide easily, so only one running worker may edit each:
  `src/App.tsx`, `src/index.css`, `package.json`, `package-lock.json`,
  `README.md`, `TODO.md`.

## Checks

```bash
npm run typecheck
npm run build
npm test
npm run check:publish
```

`npm test` is **not** green in a clean checkout. On 2026-12-24 (`d2e2c84`) 56 of
665 tests failed: 55 because they read files that are kept out of Git
(`public/models/local/`, `output/`), and one real failure in
`src/cameraNavigation.test.ts` (`SakYant3D.tsx` does not use the shared
`ExploreControls`). Compare against `main`: a change must add no new failure.
Never skip or delete a test to get a pass.

## Worker brief

Workers start with no knowledge of the conversation, so every brief is complete:

```text
Goal: <what should be true when this is done, and why>
Scope: <files or areas to change> / Do not touch: <files other workers own>
Context: read AGENTS.md, then <the docs that matter for this task>
Branch: <claude/task-name>. Push only there. No pull request, merge or deploy.
Rules: Normal mode must work on a low-end Android over 4G; VR is never required.
  Do not invent heritage facts, citations or policy titles. Flag new Khmer text
  for native review.
Done when: <specific result>, plus typecheck, build and check:publish pass and
  npm test has no failures that main does not have (see docs/SESSION-MANAGER.md).
Finish with: what changed, commit id, check results, anything unverified, and
  any question for the person.
```
