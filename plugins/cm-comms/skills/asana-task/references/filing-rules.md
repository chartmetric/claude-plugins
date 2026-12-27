# Asana filing rules

Casper reads this file from `main` at this exact path. Do not move or rename it.

Two skills follow these rules: `asana-task` in this plugin, for engineers, and
`filing-asana-tasks` in `chartmetric/casper`, for Casper. Change a rule here and both follow it.
Each skill says how it starts, how it looks people up, and how it asks and replies.

**Filing** means: check that no task exists, create it in the right place, fill in the fields, and
link it to the PR and the Slack thread.

The hierarchy is initiative → feature → task. An initiative is a top-level task on the Roadmap
board, a feature is a subtask of an initiative, and a task is a subtask of a feature.

**Each row on a working board is something product managers rank:** a feature, or a standalone bug.

- **A feature** is a row. Its section tracks its progress.
- **A task under a feature** is not a row: it shows nested under its feature. Added to the board as well,
  it would appear there twice. `Status` tracks its progress.
- **A standalone bug** is a row, so it can be ranked against the features. It has no parent, except a
  bug-fixes feature when its initiative has one (see "Pick the place"). Both its
  section and its `Status` track its progress.

**Filing never blocks, pauses or fails a PR.** If Asana fails, ship without the task and say so.

## Kinds of ask

- **Task:** a subtask of a feature, and not on a board itself. The usual case.
- **Bug or upkeep:** a standalone task on a board, unless it blocks a feature's release. See "Pick the
  place".
- **Feature:** a subtask of an existing initiative, titled `Feature: …`, also added to that
  initiative's board. Anyone may ask. First check for the same scope under this initiative and
  the others, then confirm once, naming the initiative and the closest existing feature. A clear
  yes to that question from anyone, in any earlier reply, is the confirmation: don't ask again. Give it a short
  description of its scope and fill `Initiative`. Leave the rest blank.
  - It goes in the board's Backlog. A bug-fixes feature goes on no board (see "Pick the place").
  - **A bug-fixes feature,** such as "Bugs and improvements": the question says it isn't
    recommended, gives both reasons, then asks whether they really want one on Roadmap. The reasons: bugs
    already get their own row on the initiative's board, so that they can be prioritized against its
    features, and the two boards would no longer show the same hierarchy. Name the real board: "I don't recommend a feature just for bugs. It would make the two
    boards inconsistent: on Roadmap the bugs would sit under "Bug fixes", but on Casper Product each bug
    is its own row, so that it can be prioritized against the features on that board, and "Bug fixes"
    wouldn't appear at all. Do you still want to create it?" Recommend no.
    The request itself is never the yes, however clear it was.
  - No initiative fits: create nothing, and ask which initiative it belongs to.
- **Hierarchy fix:** move a task or feature to another parent. Read its current parents first.
  Create nothing. Two of these move a bug:
  - someone says a standalone bug blocks a release: make sure the feature is on its board, set the bug's
    parent to the feature, then take the bug off the board
  - a bug under a feature no longer blocks it: add it to the board, in the section that matches its
    Status, then set its parent to the initiative's bug-fixes feature, or remove the parent if there is
    none

  Then read the bug back, and restore any field value the move dropped.

Never create or edit an initiative. Never rewrite the description of an initiative or a
feature, or of any task that already exists: images in it are lost. Add a comment instead.

## Already filed?

One task per piece of work. Check in this order and stop at the first match. **A match is a task
for the same piece of work**, one this work would finish. Read a candidate before accepting it:

- A shared thread or issue is only a lead. One thread can hold several pieces of work, each with
  its own task.
- A broad task that groups others, such as "Migrate the web app to the design system", is not a
  match for one piece of it.

1. **Same PR, thread or issue.** Search all of Asana, open and completed: every board, Unified CM
   Tasks included, and tasks on no board. Don't limit the search to a board, because most tasks are
   only nested under their feature.
   - PR: use the `app.asana.com` task link in its body. Otherwise search task text for the PR URL.
   - Slack thread: people save either the root message's link or a reply's link, and both carry
     the root's number: `p1776461959149649` in a root link, `thread_ts=1776461959.149649` in a
     reply link. Given a reply link, take the number from its `thread_ts`, not its own `p…`.
     Search the `Slack URL` field (`1206132751421626`) with a `contains` filter, once for each
     form: `p1776461959149649`, then `1776461959.149649`. **Leave out `thread_ts=`:** with it,
     Asana returns unrelated tasks. Check that a result's stored link holds the same channel and
     number.
     Some boards have no `Slack URL` field, so also search task text for both.
   - GitHub issue: search task text for its URL.
2. **Same work, another PR.** These share one task, unless owner or feature differs:
   - a stack: if the PR's base branch is another PR's branch, or its body says it is part of a
     stack, use the link in the PR below it. That PR may have merged already
   - PRs for the same work in several repos
   - a revert: use the original PR's task. Comment that the work was reverted and say so in the
     reply. Change nothing else, on the task or its feature: skip "On a match" below. If the
     original has no task, file none.
3. **Same work in the same place.** Once the place is picked, read the open tasks there: a feature's,
   including those nested under a grouping task, or for a standalone bug, the board's. For a bug, also
   read the open tasks of the feature closest to it, where older bugs sit. If one covers this work,
   comment the new case or PR on it.
4. **Flow issues: same root cause.** Flow is AI-driven, so different-looking reports often share
   one cause. Go through all of these, open or completed in the last 90 days:
   - the tasks under every feature of the Flow initiative, completed features and tasks nested
     deeper included. A board's task list leaves these out
   - the tasks about Flow under `Feature: Miscellaneous` or standalone on the Miscellaneous board,
     whatever their fields say
   - the tasks on Flow's own board, where standalone bugs sit. Find it from the Flow initiative, as
     "Pick the board" says. None found: say in the reply that the check
     was partial

   To list a feature's tasks with their dates in one call, read the feature with `opt_fields` set to
   `subtasks.name,subtasks.completed_at,subtasks.num_subtasks` and the tool's own subtask list turned
   off (`include_subtasks: false`), or only names come back. Open any task that has subtasks.

   Titles rarely name the cause, so read the likely ones' descriptions and comments.
   - Open match: comment the new case on it.
   - Completed match: a regression. Create a new task and link the old one.

**Several candidates, and reading them doesn't settle which is this work's:** update none, leave any
links as they are, ship the PR, and ask which one is right.

**On a match** (not a revert), use that task and create nothing. Then:

- It is a standalone bug, with or without a bug-fixes feature as its parent, and it now blocks a
  release: move it as "Hierarchy fix" says. This comes before the next two.
- It has any other parent: keep it, even for a bug that would now be standalone.
- It has no parent: a bug or upkeep that blocks no release goes under its initiative's bug-fixes feature
  if there is one, and otherwise stays that way. Any other task goes under the right feature.
- Leave it on the boards it is already on, unless it just moved under a feature it blocks. Add it to another only when it is a standalone bug that isn't
  on the board "Pick the board" gives.
- Fill `Initiative`, `Planner`, `Slack URL`, assignee, and `Layer` and `Improvement/Feature` where it
  has them, only where blank. Never replace a value.
- Its feature isn't on its board: add it, as "The feature goes on the board" says. Do this before
  filling fields.
- It is Done: reopen it only if this work is a regression of it. Otherwise just link it.

A search filter on `Initiative` is silently ignored and returns unrelated tasks. To find an
initiative's tasks, walk initiative → features → tasks, and read its board for standalone bugs.

## Pick the place

Read Roadmap (`1221039028131165`) live every time: its top-level tasks are the initiatives, and
their subtasks are the features. Never use a saved list. Skip completed features. A list of
subtasks doesn't show which are completed unless you ask for it, so check the feature or task you are
about to use.

A task under a feature goes directly under it, even where older tasks are nested deeper.

**Bugs and upkeep.** A bug is something that exists and is broken, or gives wrong or missing results.
Teaching it something it was never meant to do is new work, not a bug. Upkeep is cleanup, speed or
refactoring work on something that exists. Work an open feature already plans, such as a
cleanup its description lists, isn't upkeep: it is one of that feature's tasks.

| The bug or upkeep | Goes |
|---|---|
| Blocks the release of an open feature | Under that feature, like any other task |
| Anything else, however serious | Standalone: its own row on the board of the initiative it belongs to. Its parent is that initiative's bug-fixes feature if there is one, otherwise none |

- **It blocks a release** when a feature isn't released yet and can't be until this is fixed. Either
  someone says so, or the bug breaks what that feature is adding. A cosmetic bug in unreleased work
  doesn't block it.
- **A feature that is already live, or never ends, has no release to block.** `Feature: Answer Quality,
  Citations & Trust` is ongoing work, so a wrong Flow answer is standalone.
- **No sign that it blocks one:** it is standalone, and there is nothing to ask. Asana doesn't record
  whether a feature is released, so look for a sign: someone mentions a launch, or the broken part is
  what the feature is still building.
- **There is a sign, but you can't tell:** make it standalone, and ask whether it blocks that feature.
- **The initiative it belongs to** is the one whose title or description, or a feature's, covers the thing
  that is broken. None does: `Initiative: Miscellaneous`. A bug someone hit in Flow belongs to Flow's
  initiative, wherever the fix lands. A security hole in a product stays with that
  product's initiative: a private onesheet that anyone can open is Onesheet's. One in no single product,
  such as login or infrastructure, belongs to `Initiative: Security phase 1`, however urgent it is, and
  not to Security & Reliability. If phase 1 is completed or gone, its initiative is Security &
  Reliability, but it still goes on the Security vulnerabilities board (see "Pick the board").
- **A bug-fixes feature** is an open feature, under the bug's own initiative on Roadmap, whose title says
  it holds that initiative's bugs in general, such as `Feature: Bug fixes` or `Feature: Bugs`. One about
  a single area isn't, such as `Feature: Billing & API Authorisation Fixes`. Upkeep goes there only if
  the title covers it too, such as "Bugs and improvements". Several fit: use none, and say so.
- It only groups the bugs on Roadmap. The bugs are the rows on the working board, so never add the
  bug-fixes feature itself to a working board or move its section: each bug would show there twice.
- Never propose a bug-fixes feature, and create one only when a person asks for it and then confirms (see "Kinds of
  ask"). When there is none, a standalone bug has no parent.

**Everything else:**

| Situation | What to do |
|---|---|
| One feature clearly fits | File there |
| It rebuilds something that exists | File under the current feature, then propose a "v2" feature |
| Nothing fits | File under `Feature: Miscellaneous` and say so. If the work belongs to an initiative, propose a feature there. The task's `Initiative` is the one the work belongs to, or Miscellaneous if it belongs to none |

- **Choose by what is wrong or changing, not by where it was noticed.** Flow having no TikTok
  video data is about answer quality, even when it was noticed in a scheduled digest. An
  always-on agent that stops running is about always-on agents.
- **Two features still fit equally well:** file under the best guess, then ask one question.
- **The work needs a feature that doesn't exist:** file under `Feature: Miscellaneous` for now and
  propose the feature. Once someone confirms, create it, add it to its board, move the task under it,
  and fill in the fields that board adds, such as `Layer`.
- **The requester named a feature that looks wrong,** or named one for a bug that doesn't block it: file
  it where these rules say, and say why.
- **The work belongs to an initiative but sits under `Feature: Miscellaneous` for now:** its
  `Initiative` is still the one it belongs to. Until it moves, it shows on the Miscellaneous board.

## Pick the board

This is the board a **feature** or a **standalone bug** goes on: the board of the initiative the feature
is under, or the bug belongs to. A task under a feature shows there through its feature.

An initiative with its own board says so in its Roadmap description, on a line of its own:
`Board: <link to the board>`. Read the description live every time, and use the first step that gives
a board:

1. **The link.** Read `html_notes`, because Asana can show the link as just the board's name. The
   board's ID is the number after `/project/` in the link, or after `/0/` in an older one. Only
   `Board:` lines count, not other links in the description. Use the link only if those lines, taken
   together, link to exactly one board, and that board opens, isn't archived, and isn't Roadmap or
   Unified CM Tasks. In every other case, such as no line, no link on it, a link to something else, or
   links to two boards, go to step 2.
2. **The name.** Search Asana's projects for each main word of the initiative's name, one word at a
   time: a whole phrase often finds nothing. A board fits only if its name is clearly about this
   initiative, it isn't archived, it isn't Roadmap or Unified CM Tasks, and it has all four standard
   fields (see "Fields"): older boards with similar names lack some. A board shared by several
   initiatives, such as "Onesheet & Mobile, etc.. board", fits each of them. Exactly one fits: use it.
   Say in the reply that you matched it by name, and give the line the initiative should have:
   `Board: <link>`.
3. **Neither:** no board fits, several do, or the search failed. Use the Miscellaneous board
   (`1221814524417399`), and say which of these happened in the reply, naming the boards if several fit.

If you couldn't use a `Board:` line the initiative already has, the reply also says what is wrong with
it, and that the right line should replace it.

`Initiative: Miscellaneous` always uses the Miscellaneous board: skip the steps, and don't ask for a
link.

A standalone security hole in no single product always goes on the board named "Security vulnerabilities
board", even once `Initiative: Security phase 1` is completed: skip the steps, and find it by that name.
If you can't find it, use the steps.

Never stop to ask which board to use, and never add the `Board:` line yourself: a person does that.

A feature or bug on the Miscellaneous board keeps its real initiative, and so do a feature's tasks. Never put
anything new on Unified CM Tasks: it is being retired.

## Fields

| Field | ID | Value |
|---|---|---|
| Assignee | built in | Whoever writes the code. When Casper writes it, the person who asked. Blank when someone only asks for a task, or when nobody asked |
| Planner (people) | `1206124268189011` | The person who asked: a list with their Asana user ID. An engineer who starts the work themselves is the person who asked. Blank when nobody asked |
| Initiative (reference) | `1221435174652801` | A list with the task ID of the initiative on Roadmap: `["<ID>"]`. Never a feature's ID |
| Status (one option) | `1221080248827359` | See "Status" |
| Slack URL (text) | `1206132751421626` | The thread's link. Leave out when there is none |

Some boards, such as Flow Product and Casper Product, also have `Layer` and `Improvement/Feature`. Fill
them in wherever the board has them. A task on two boards can show each twice: set the
ones from the board "Pick the board" gives.

- **Layer:** Agent when the change is in how the AI answers or acts (prompts, tools, the agent
  backend). Product when it is in the screens, the Slack or Telegram bot, or an API or web app
  behind them. Both when both.
- **Improvement/Feature:** Bug when something is broken or gives wrong output. Improvement when
  it works but should be better. New Feature for a new capability. New Version for a rebuild of
  something that exists ("New Version - Existing Feature"). Refactoring for code-only work.

Leave every other field alone. PMs set Urgency Score. Casper Product's old `PM` field is not
used: set `Planner`.

**Options go by name.** Asana wants an option's ID, and the same option has a different ID on each
board. Read the board's fields before filing (for a task under a feature, the feature's
board), asking for each field's type and its options' names,
IDs and whether they are enabled. For each value you want to set, use the ID of the one enabled option
with that exact name, ignoring case. Never pick the closest one, create an option, or reuse an ID from
memory or another board.

- `multi_enum` fields take a list of option IDs, `enum` fields a single one. If you need two values and
  the field takes one, such as both Layers, set neither.
- No enabled option has that name, or more than one does: leave the whole field out of the update, even
  if another value for it did match, because a partial list could replace what is there. The field
  keeps the value it already has, and stays blank if it had none.
- Name every field you left out, and why, in the reply.

**Order of calls, standalone bug:**

1. Create it on its board, in the section that matches its Status, with its title, description and
   assignee.
2. If its initiative has a bug-fixes feature, set that as the parent. The bug stays on the board. If
   this fails or is refused, carry on with the fields and the PR link, and say it isn't grouped.
3. Set the fields.

**Order of calls, task under a feature.** It gets its fields from the board its feature is on, so the
feature goes first:

1. Put the feature on its board, if it isn't there (next).
2. Create the task with `parent` = the feature, plus its title, description and assignee. Don't add
   it to any board.
3. Set the fields.

If a later call fails, retry that call. Never create the task again. If step 1 keeps failing or is
refused, carry on: create the task, or keep the one you matched, then read it back to see which fields
it has, set those, and say which are missing.

**The feature goes on the board.** Being under an initiative on Roadmap doesn't put a feature on that
initiative's board. When you create a task, or match an existing one, read its feature's boards. If the
feature isn't on the one "Pick the board" gives, add it, without asking. Skip this for a revert, and
when you are only changing a task's status, unless the task has no `Status` field.

- Section: In progress when the task is In progress or In Review, otherwise Backlog. Match section
  names as "Status" says.
- Fill `Initiative` on the feature if it is blank. Change nothing else on it, `Status` included.
- The board has no `Initiative` field: add the feature to the board anyway, and fill the field in if
  someone says yes to adding it (see "A board missing standard fields").
- A feature already on that board stays in the section it is in, with one exception: "A feature
  starts with its first task" (next).
- A bug-fixes feature never goes on a board: skip all of this for it.
- `Feature: Miscellaneous` goes on the Miscellaneous board, even when a task parked under it
  belongs to Flow. Add it to Backlog whatever the task's status, and never move it after that.
- Say in the reply that you added it. If the call fails, say that instead: the task is still filed.

**A feature starts with its first task.** Whenever you move a task to In progress or In Review, or
create it there, read its feature's section on the feature's board. If that is Backlog, move the
feature to In progress, without asking. Adding it to the same board again with the new section moves it.

- This is the only move you make. People do the rest, such as Being reviewed: a feature can hold many
  tasks, so one task's progress doesn't say the whole feature is there.
- Leave it alone when it is in any other section, when it is completed, when the board has no
  In progress section, for `Feature: Miscellaneous`, for a bug-fixes feature, and for a revert.
- Move only its section. Its `Status` stays as it is.
- Say in the reply that you moved it. If the call fails, say that instead, and carry on.

**A board missing standard fields.** Every board should have `Initiative`, `Status`, `Planner` and
`Slack URL`. If any of the four is missing:

1. File the task with the fields it has. Keep the thread link in the description.
2. **Always ask permission to add the missing ones,** naming the board and the fields: "Security &
   reliability improvements has no Planner or Slack URL field. Can I add them?"
3. After a yes, add the existing shared fields to the board by the IDs above, then fill them in on
   the task, and `Initiative` on a feature you added to that board. Never create a new field with
   the same name. If you can't add them, say so and ask the person to add them.

Never add a field to a board without that yes. No answer means the board stays as it is.

## Status

| When | Status |
|---|---|
| Someone asks for a task | Todo |
| Someone, or Casper, starts coding | In progress |
| The PR is open | In Review |

- The Status option has no match: leave the task's current Status as it is, and say so.
- **Section, for a standalone bug,** and for an older task that is on an initiative's board itself: set
  it whenever you set the Status or add it to a board. Backlog for Todo, In progress for In progress, Being reviewed for
  In Review.
- A task that already exists moves forward with the work. When coding starts, move it to
  In progress unless it is already In Review or Done, and fill the blank fields "On a match" lists.
  When the PR opens, move it to In Review unless it is Done or the PR is a revert.
- Read a board's sections live and match by name, ignoring numbers: "1) In progress" is
  In progress. No match: leave the section alone.
- A task with no `Status` field usually isn't in the right place yet: it has no feature or board, or its
  feature isn't on its board. Fix that first, as "On a match" says. If it still has none, because it sits under some other task, leave its
  Status and say so.
- "Done" means the task is completed in Asana, or its Status is Done.
- If coding starts and there is no task, don't create one yet. It is created when the PR is
  about to open, so abandoned work leaves no task behind. If someone asks for a task now, create it.
- Nothing here moves or completes a task when its PR merges. A person marks it complete.

## Title

`<PREFIX>: <the work in plain words>`, under about 80 characters, written as if no PR existed.
Non-engineers read these boards. For a stack or several PRs, name the whole piece of work. Endpoint paths and table names are fine when they are the
subject. Leave out PR numbers, `fix:`-style prefixes, branch names, repo names and file paths.

- Too much: `BE: hotfix(sns) filter out null code entries in audience-stats responses (PR #6871)`
- Better: `BE: Fix 500 on YouTube/TikTok artist audience stats`

A title that already starts with a prefix keeps it. Otherwise use the first match:

| The work | Prefix |
|---|---|
| `melodi-worker`, `casper` (also called `kevin-slack-bot`) | `AI:` |
| `chartmetric-flow`, `chartmetric-flow-slack-bot`, or an issue hit in Flow but fixed in the API or web app | `FLOW:` |
| API and web app together | `PE:` |
| `chartmetric-api` | `BE:` |
| `chartmetric-web-app`, `chartmetric-design-system` | `FE:` |
| `chartmetric-mcp`, `chartmetric-maestro-mcp` | `MCP:` |
| `chartmetric_data_script`, `data_infra`, `data_utils`, `chartmetric-data-ssr` | `DE:` |
| `chartmetric-infra`, `terraform-modules` | `INFRA:` |
| `admini-tool` | `ADMIN:` |
| `chartmetric-native-mobile-app` | `MOBILE:` |
| Sales Engineering work with no repo of its own | `SE:` |
| Anything else | `PE:` |

An issue hit in Flow always gets `AI:` or `FLOW:`, wherever the fix lands. While the cause is
unknown, use `AI:` when an answer or an agent's behavior is wrong and `FLOW:` for anything on screen.

## Description

Always write one, as `html_notes` wrapped in `<body>…</body>`. Allowed tags: `strong em u s code
ol ul li a blockquote pre h1 h2 hr`. Asana rejects `<p>` and `<br/>`. Leave out empty sections.

```html
<body>
<h2>Outcome</h2><ul><li>What someone gets, or what the customer hit.</li></ul>
<h2>Root cause</h2><ul><li>Bugs only. Repo and mechanism. Say "suspected" if not confirmed.</li></ul>
<h2>Scope</h2><ul><li>What done looks like.</li></ul>
<h2>Links</h2><ul><li><a href="…">Slack thread</a></li><li><a href="…">Fix for the null names</a></li></ul>
</body>
```

Link labels describe the target. Never use a bare "PR #97".

**The PR body** carries exactly one `app.asana.com` link, to the task that PR implements:
`Asana: [<task title>](<task URL>)`. Asana attaches the PR to every task linked there, so don't
list related tasks in it. A revert PR links the original PR's task.

**The URL in that line** is always `https://app.asana.com/0/0/<task id>/f`, for every task. Don't paste
the `permalink_url` Asana returns:

- For a task on no board, like every task under a feature, it is the short
  `/1/<workspace>/task/<task id>` form. Asana's GitHub job skips that form and still reports success.
- Right after a task is created, it can go through the assignee's private My Tasks list instead.

If the PR already links the right task by the short form, change only the URL, and only when the PR is
yours or the user's. Leave any other link to the right task as it is.

**A PR that conflicts with its base branch** can't be attached yet: GitHub doesn't run the job on it.
Add the link anyway, and say the PR gets attached only once the conflicts are fixed. The push that
fixes them doesn't start the job, which runs only when a PR is opened, reopened or edited. So once
GitHub shows no conflicts, and not while it is still working that out, change a few words in the PR's
description, keep the link, and check the attachment. A blank line at the end isn't enough: it can be
stripped. Do this only when the PR is yours or the user's. On someone else's, tell the user what is
needed.

## When to ask

File first and ask after. Ask one question, with a recommended answer. No answer means the task
stays where it is. If several apply, ask the first and mention the rest:

1. a bug may block a feature's release, and you can't tell
2. two features fit equally well
3. a new feature is needed, including a "v2"

Missing board fields are separate: always ask permission to add them (see "Fields"), even next to
one of these questions. Number the two, and say what a plain yes means: `Reply "yes" for both, or
say which one.`

Creating a feature is the exception: always confirm it first.

Say in the reply, without asking: the task link, its feature and initiative, or for a standalone bug
its board, its initiative and its bug-fixes feature if it has one, why if it was a judgement call, the feature if you added it to a board, and anything left blank, such as a Planner
who isn't in Asana.

## PRs that need no task

- Dependency-bot PRs, such as Dependabot or Renovate.
- Casper's own memory or skill tweaks: changes Casper makes to itself that nobody asked for.

Reverts are not on this list: they reuse the original PR's task.
