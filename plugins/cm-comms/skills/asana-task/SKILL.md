---
name: asana-task
description: >-
  File Asana task(s) under the right Chartmetric Roadmap feature, or a bug on its product's board,
  from the session, a PR, free text, a Slack thread, or a GitHub issue. Checks for an existing task
  first, picks the place from the live Roadmap, prefixes the title (BE:/FE:/MCP:/PE:/…),
  fills Initiative, Planner, Status and Slack URL, and links the PR through its body. Also moves
  an existing task's status, and creates a feature or fixes a task's parent on request. Given a
  Slack URL, reads the thread, can split it into N tasks, and drafts a reply. Triggers -
  /asana-task, "create asana task", "asana task from this slack thread", "asana task from this
  github issue", "file this in asana", "make CM task". Override with prefix=<TOKEN> or
  assignee=<Name> in args.
---

# File an Asana task

## First: read the rules

Read `${CLAUDE_PLUGIN_ROOT}/skills/asana-task/references/filing-rules.md` in full before anything
else. It holds the boards, fields, where each task goes, duplicate checks, statuses, titles and
descriptions, and Casper follows the same file. This skill covers only what is specific to an
engineer's session. If the two disagree, the rules file wins.

If you can't read it, file nothing and say so: never file from memory. A PR still ships without
the task.

## Inputs

Take these from the message, the args and the session:

1. **What the work is.** With no title, thread, PR, issue or session context to derive it from,
   ask once.
2. **Slack URL:** `https://*.slack.com/...`. See "Reading a Slack thread".
3. **PR URL:** `https://github.com/<owner>/<repo>/pull/<N>`. See "Linking a PR".
4. **Issue URL:** `https://github.com/<owner>/<repo>/issues/<N>`. See "Reading a GitHub issue".
5. **`prefix=<TOKEN>`:** overrides the title prefix.
6. **`assignee=<Name>`,** or plain phrasing ("assign it to Jay"). Look the name up with
   `mcp__claude_ai_Asana__search_objects` (`resource_type: "user"`). Several matches or none: ask.
7. **Count:** one task by default. "Create N tasks" splits the thread or context by topic, one per
   distinct piece of work. PRs in a stack, or for the same work across repos, are one task.
8. **Description:** use the user's text when they give it. Otherwise write it from the session,
   thread, PR or issue. With nothing to go on, ask once for a sentence or two.

## Who is who

| Field | Value |
|---|---|
| Assignee | `assignee=` when given. Otherwise `me` if the user is writing the code (session work, or their PR), and blank if they are only asking for a task |
| Planner | The person who asked: the Slack thread's or issue's requester, looked up by name in Asana, or `me` if it was the user. Not found, or several matches: leave blank and say so |
| Followers | `me` |

`Planner` takes a list with a user ID, so look yours up once with
`mcp__claude_ai_Asana__get_me`. `me` works for assignee and followers.

## Workflow

1. **Already filed?** Run checks 1 and 2 in the rules. On a match here or in step 4, use that
   task: update it as the rules say, its feature's board included, then go to step 7. A revert only
   adds a comment to it, and links it in the revert PR's body.
2. **Pick the place** from the live Roadmap: under a feature, or standalone for a bug or upkeep that
   blocks no release.
3. **Pick the board** for the feature or the standalone bug. A task under a feature goes on no board
   itself. Read the initiative's `html_notes` with `mcp__claude_ai_Asana__get_task`.
   To match by name, use `mcp__claude_ai_Asana__search_objects` (`resource_type: "project"`), then
   `mcp__claude_ai_Asana__get_project` for each candidate's fields.
4. **Same work there?** Run check 3 in the rules on that place, then check 4 for a Flow issue. Create
   nothing before both are done.
5. **Pick the status:** `Todo` for a request, `In progress` when the user is coding and asks for a
   task before the PR, `In Review` when the PR is open.
6. **Create,** in the rules' order of calls. A standalone bug: `mcp__claude_ai_Asana__create_tasks` with
   `project_id`, `section_id`, `name`, `html_notes`, `assignee` and `followers`. If its initiative has a
   bug-fixes feature, set `parent` to it with `mcp__claude_ai_Asana__update_tasks`. Then the
   `custom_fields` call below. A task under a feature:
   - The feature, if it isn't on its board yet: `mcp__claude_ai_Asana__update_tasks` with
     `add_projects` (board and section), then `custom_fields`, as "The feature goes on the board" in
     the rules says.
   - `mcp__claude_ai_Asana__create_tasks` with `parent`, `name`, `html_notes`, `assignee` and
     `followers`. Leave out `default_project` and `project_id`: the task goes on no board.
   - `mcp__claude_ai_Asana__update_tasks` with `custom_fields`, an object keyed by field ID. Get the
     option IDs from `mcp__claude_ai_Asana__get_project` with `opt_fields` set to
     `custom_field_settings.custom_field.name`, `….resource_subtype`, `….enum_options.name` and
     `….enum_options.enabled`.
7. **Link the PR,** if there is one, and **draft the Slack reply,** if there is a thread.
8. **Report,** then ask the one question the rules call for, if any. If the board is missing standard
   fields, also ask permission to add them. After a yes, use `mcp__claude_ai_Asana__update_project`
   with `add_custom_fields`, then fill them in on the task.

**Only a status change** ("I'm starting on this task"): update the task as "Status" in the rules
says, blank fields included, and stop. Its feature changes only if the task has no `Status` field, or
if this task is starting and the feature is still in Backlog ("A feature starts with its first task").

**A new feature or a hierarchy fix:** follow "Kinds of ask" in the rules. Confirm a new feature
with the user before creating it.

## Reading a Slack thread

URL format: `https://chartmetric.slack.com/archives/<CHANNEL_ID>/p<TS_NO_DOT>[?thread_ts=<PARENT_TS>]`

- `channel_id` = the segment after `/archives/`.
- Parent ts = the `thread_ts` query param when present (the `p…` segment is then a reply).
  Otherwise convert `p…` by inserting a `.` before the last 6 digits:
  `p1776461959149649` → `1776461959.149649`.

Read the whole thread with `slack_read_thread` (`channel_id` + parent ts) — replies usually
carry the decision, fix, and PR links. Use it for the title, `html_notes`, and any PR to link.

## Reading a GitHub issue

```bash
gh issue view <N> --repo <owner>/<repo> --json title,body,comments,labels,url,assignees
```

- Rewrite the title in task language, as the rules say. Don't copy the issue title.
- The issue's repo picks the prefix. Its author is the person who asked.
- Link the issue under `<h2>Links</h2>` with a descriptive label.
- If the issue has an assignee and no `assignee=` was given, ask whether to use them.
- Read-only: do not comment on, label, or close the issue.

## Linking a PR

PRs often exist before the task. Asana's **Github PR** section on a task is an *external
attachment* created by the GitHub↔Asana integration — it is not a writable custom field, and
the Asana MCP has no attachment-create tool. The integration fires when the **PR body contains
an `app.asana.com` task URL**.

**Never put the PR URL in the `PR Preview Link` custom field** — that
field is for a deploy-preview URL, not the pull request.

**The task URL is always `https://app.asana.com/0/0/<task id>/f`**, here, in the Slack reply and in your
report. Don't use the `permalink_url` a tool returns: "The PR body" in the rules says why.

When the task exists before the PR, put `Asana: [<task title>](<task url>)` in the body at creation
and the Github PR section fills on its own. `/cm-skills:ship-pr` adds that line itself, so skip
this section when it asks you to. When the **PR already exists**, patch it:

```bash
# parse owner/repo/N from the PR URL
gh api repos/<owner>/<repo>/pulls/<N> -q .body > /tmp/.../body.md   # scratchpad, not the repo
# append:  \n\nAsana: [<task title>](<task url, in the form above>)
#          \nSlack: <slack thread URL>   # only if a Slack URL was given and isn't already in the body
gh api repos/<owner>/<repo>/pulls/<N> -X PATCH -F body=@/tmp/.../body.md
```

- **Never `gh pr edit`** — it fails on some Chartmetric repos (deprecated projects-classic
  GraphQL). Always the `gh api ... -X PATCH` form above.
- **If the PR body already contains an `app.asana.com` link**, add nothing, and report which task it
  points at. If that is this task, by its short `/1/<workspace>/task/<task id>` link, and the PR is the
  user's, change only that URL to the form above.
- If the `gh api` PATCH fails, report it; the task itself is already created and correct.
- When you add the line, preserve the existing body exactly and only append. Do not reformat or re-wrap
  it. The only other edits allowed are the URL change above and step 4 below.
- **Exactly one `app.asana.com` URL in the PR body.** The integration attaches the PR to every
  task URL it finds, so listing follow-up tasks under "Relevant Links → Other" silently links
  the PR to work it does not implement. With N tasks, each PR gets only the task it implements.

### Check that the PR is attached

Do this for every PR whose body links this task, whether or not you added the line:

1. **Already there?** Read the task's attachments (`mcp__claude_ai_Asana__get_attachments`). The PR is
   there, whoever added it: done.
2. **The workflow.** Most code repos have a "Create Asana PR Attachment" workflow
   (`.github/workflows/*asana-attachment*`), which runs when a PR is opened, reopened or edited. A repo
   without one, such as `claude-plugins`, goes to step 5.
3. **Conflicts.** Run `gh pr view <N> -R <owner>/<repo> --json mergeable`. `UNKNOWN`: run it again, at most
   3 times, 10 seconds apart. Still `UNKNOWN`: stop here, and say the PR isn't attached and GitHub hasn't
   said whether it has conflicts. `CONFLICTING`: stop here, and say what the rules say about a PR with
   conflicts. Don't fix the conflicts unless the user asks.
4. **Start it, once.** If you haven't edited the body and the PR is the user's, change a few words in it,
   as the rules say: the conflicts may have been fixed since the link was added. After any edit, yours
   just now or the added line, wait 30 seconds and read the attachments. Not there: wait another minute
   and read them once more.
5. **By hand.** Still not there: say it isn't attached, and that "Add GitHub pull request" on the task in
   Asana does it by hand.

## Replying in the Slack thread

Only when a Slack URL was given. After the task(s) exist, create a **draft** reply with
`mcp__claude_ai_Slack__slack_send_message_draft` (`channel_id` + parent ts as `thread_ts`),
never `slack_send_message`. The user reviews and sends it.

```
Created Asana task(s):
• <Short title>: <task URL> (under <Feature>, <Initiative>; for a standalone bug: on <Board>, <Initiative>)
```

For a match, start with "Already tracked in Asana:" instead. If the draft fails (e.g. `draft_already_exists`), report it and
include the message text so the user can paste it.

## Output

Report in about 3-5 lines:

- Task title, linked to the task URL, and whether it is new or already existed
- Its feature, or that it is a standalone bug, with the initiative and board, and why if it was a
  judgement call. Say if you added the feature to its board or moved it to In progress, or if the board
  didn't come from the initiative's `Board:` link
- Assignee, Planner and Status, and any field left blank
- Whether the PR body was patched, skipped (already linked: name the task), or failed, and whether the
  PR is attached. If conflicts stop that, say what to do once they are fixed
- Whether the Slack reply draft was created (with `channel_link`), skipped, or failed

## Examples

> `/asana-task Weekly digest has no TikTok video-level data https://chartmetric.slack.com/archives/C0AJ1LU8ETT/p1776806127834209`

→ A request, so no assignee, `Todo`, and Planner = whoever reported it in the thread. The cause is
in `melodi-worker`, so "AI: Flow weekly digest has no TikTok video-level data". The digest is live and
should have it, so this is a bug that blocks no release: standalone on Flow Product, in Backlog.
Reply drafted.

> `/asana-task https://github.com/chartmetric/chartmetric-api/pull/6871` (the user's PR)

→ "BE: Fix 500 on YouTube/TikTok artist audience stats": no `hotfix(sns):`, no PR number. A bug in
something long live, so it is standalone. Its initiative has no board of its own, so it goes on the
Miscellaneous board, in Being reviewed, `In Review`, assignee = me. Patches the PR body and checks that
the PR was attached.

> `/asana-task Settings tab for the Casper console` (session in `casper`, no PR yet)

→ "AI: Settings tab in the Casper console" under `Feature: Casper Chat API & Console` (Casper), which
is on Casper Product. `In progress`, assignee and Planner = me.

> `/asana-task create 2 tasks from https://chartmetric.slack.com/archives/C0AJ1LU8ETT/p1776806127834209?thread_ts=1776806100.000100 assignee Jay`

→ Parent ts `1776806100.000100` from `thread_ts`. Two tasks, one per distinct piece of work, each
in its own place, assignee = Jay. One reply draft lists both.
