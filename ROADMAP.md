# Roadmap

Short what/why items. Implementation details live in the task plans, not here.

- [x] **Type and Mode fields.** Read the `Type:` and `Mode:` header lines of a `PLAN.md` and show
  them as their own table columns, as badges in the hero and on the open tasks below it, and in
  the task page sidebar. Why: plans now record what kind of work a task is (research, feature,
  fix, ...) and how a session runs it (interactive, normal, autonomous).
- [ ] **Subtasks.** A folder named `<parent folder>__<step>-<slug>` is a subtask of the task folder
  with exactly the name before `__` (open or done). Group subtasks under their parent in the lists
  (indented, or an "N subtasks" counter with progress). The parent's page lists its subtasks, and a
  subtask's page links back. The hero always shows a parent. A done subtask whose parent is still open
  stands on its own in the done list; once the parent is done it is grouped under it. A subtask whose parent is missing is
  shown on its own as "orphan". Why: autonomous runs split one task into subtasks run by separate
  sessions, and they should read as one unit.

## Later

- `Claimed:` marker: show when an open task is being run by another session.
- `Roadmap:` header line: show which roadmap items a task covers.
