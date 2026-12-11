# How this fork works

This repository is a fork that is run in its own right. Its `main` takes
merges regardless of what upstream does. Changes meant for upstream are
reviewed here first and offered upstream afterwards.

Fork-only files are new files (`.github/workflows/fork-*.yml`, this page,
`.github/CONTRIBUTING.md` and `CLAUDE.md`). Upstream's own files are not
edited for fork purposes, so syncs do not conflict on them.

## Making a change

Everyone follows these steps, people and coding agents alike.

1. Start every change on a new branch. Never commit to `main` and never push
   to it; the `main` ruleset refuses pushes anyway.
2. Name the branch by type: `fix/`, `feat/`, `ci/`, `docs/`, `refactor/` and
   so on, then a short theme, for example `fix/api-client-ip-headers`.
   A change meant for upstream goes on `up/<type>/<theme>` instead, cut from
   upstream's `main` (see [Offering a group upstream](#offering-a-group-upstream)).
3. Open a pull request into `main`.
4. Give it exactly one label:
   - `upstream`: meant to be offered to upstream.
   - `fork-only`: stays in this fork.

   The `pr-label` check fails until exactly one is set, and `main` requires
   it. Upstream syncs and Dependabot pull requests are exempt.
5. Merge with a merge commit once the checks pass.

The label is what says where a change is going; `pr-label` checks only the
label. Use the branch names in the table below all the same: `Fork upstream
PR` only offers `up/` branches, so an `upstream` change must be on one before
it can be offered. `pr-label` leaves a notice, not a failure, when `upstream`
is on any other branch.

## Branches

| Branch | Purpose |
|---|---|
| `main` | The branch that is run. Changes arrive by pull request, merged with a merge commit. |
| `<type>/<theme>` | A change for this fork, for example `fix/…`, `feat/…`, `ci/…`, `docs/…`. Labelled `fork-only`. |
| `up/<type>/<theme>` | A group of related changes for upstream. Cut from upstream's `main`, or from a group upstream is still reviewing. Linear, no merge commits. Labelled `upstream`. Kept until upstream closes its pull request and every branch built on it has been rebased. |
| `review/<type>/<theme>-N` | Follow-up commits for a group, reviewed here before they reach `up/<type>/<theme>`. Labelled `upstream`. |
| `sync/upstream-<sha>` | Made by the sync workflow. Deleted by it once finished. No label needed. |

Older groups named `up/<theme>` keep their names until they are closed.

## Offering a group upstream

1. Cut `up/<type>/<theme>` from upstream's `main` and add the commits. Commits
   carry no tool attribution. A change that needs a group upstream has not
   merged yet is cut from that group's branch instead: see
   [Building on a group under review](#building-on-a-group-under-review).
2. Open a pull request into `main` here with the `upstream` label. Write the
   description for upstream's readers, following upstream's template, and
   include a visible line starting `AI disclosure:` that says which tool was
   used and to what extent. Upstream's `AI_POLICY.md` requires this.
3. Review and merge it (merge commit).
4. If it should not be offered yet, switch the label to `fork-only` before
   merging and back to `upstream` when it should be. Adding `upstream` after
   the merge starts the workflow too.
5. `Fork upstream PR` checks the branch and comments a link on the pull
   request. The link opens upstream's "Open a pull request" page with the
   title and description filled in.
6. Click the link, check the commits shown match the ones in the comment, and
   create the pull request.

The workflow sends nothing upstream and holds no token that could. The pull
request is created in the browser, by you.

The workflow refuses when:

- the branch has moved since the merge
- the branch contains a merge commit
- its changes are already upstream, or conflict with upstream
- upstream already has a pull request from the branch, open or closed
- the disclosure line is missing, empty, or hidden in an HTML comment
- a commit carries a `Co-authored-by:` or `Assisted-by:` trailer, or the
  words "generated with"
- the branch is built on a group and one of the conditions under
  [Building on a group under review](#building-on-a-group-under-review) holds

If the label does not start the workflow, run it by hand from the Actions tab
with the pull request number.

### Issues and release notes

Upstream does not require an issue for every pull request; about half of
the external pull requests it merges link none. Open one only where it does
a job:

- **A new feature or a change in behaviour:** open the issue first, before
  writing the code, so the maintainer can agree or redirect the design.
- **A bug users would notice:** open one if it is worth tracking or others
  may hit it. Otherwise a pull request with a clear description is enough.
- **A small fix, documentation or examples:** open the pull request alone.

Upstream turns off blank issues: use its bug, feature, documentation or
housekeeping form. When an issue exists, start the commit summary with
`Closes #N:` (or `Fixes #N:`) and fill in the template's `Fixes:` line.

Do not edit `docs/release-notes/` or `CHANGELOG.md`. The maintainer writes
the release notes in the release commit, and an entry from a group would
conflict with it. To help him, give the description a one-line summary in
the style of the release-note bullets: an imperative sentence, with the
issue number when there is one.

Opening an issue upstream is done by a person, like the pull request itself.

### Using the link

- The link carries the title and description as they were when the workflow
  ran. If either changes afterwards, run the workflow again for a new link.
- A very long description does not fit in a link. The comment says so, and
  the description is pasted by hand.
- If the link shows a GitHub error page, use the second link in the comment,
  which carries the title only, and paste the description. For a branch built
  on a group, change the numbers as the comment says.
- If the page shows commits other than the ones listed in the comment, do
  not create the pull request.
- GitHub ticks "Allow edits by maintainers" by default. Untick it unless
  upstream should be able to push to the branch.
- Once the upstream pull request exists, the workflow refuses to post another
  link for that branch.

### Tracking what upstream has not merged

`Fork upstream link` runs daily and can be run by hand. For each `up/` pull
request here, it looks up the pull request upstream opened from the same
branch. A failed upstream lookup fails the run.

It keeps one issue here for each group, labelled `upstream-tracking`, from
the time its pull request here is merged with the `upstream` label until
upstream merges it. So the open issues with that label are what upstream has
not merged yet.

- **Merged here, not offered yet:** the issue is titled "Not yet offered",
  also carries the `upstream-waiting` label, and names the pull request here
  and the day it was merged. The open issues with that label are the queue
  of what is ready to offer, for when upstream can take another pull
  request. If the change will not be offered, close the issue by hand: it
  stays closed.
- **Offered:** the same issue becomes the tracking issue. It links to the
  upstream pull request and gives its state, the pull request here, and any
  group the branch is built on. It loses the `upstream-waiting` label. If
  it had been closed, it is opened again while upstream's pull request is
  open.
- **Upstream merges:** the workflow says so on the issue and closes it.
- **Upstream closes without merging:** the workflow says so on the issue and
  leaves it open. Decide what to do with the branch, then close the issue by
  hand. It stays closed unless upstream reopens its pull request.
- **Closed by hand while upstream is still open:** the workflow opens it again.

The issue is the one place here that links to the upstream pull request. The
workflow keeps a comment on the `up/` pull request, and on each `review/`
pull request for the group, that gives the state and points at the issue.
Where there is no issue, because upstream merged before one was opened, the
comment names the upstream pull request in code formatting. A pull request
that is still waiting to be offered gets no comment from this workflow. A
`review/` pull request gets it on the daily run while open, and as soon as it
merges. Until the upstream pull request exists, no comment is posted on the
pull requests here.

GitHub adds a "mentioned this pull request" entry to upstream's pull request
for every pull request, issue or comment here that links to it. Keeping the
link in the issue keeps that to one entry for anything offered from now on;
entries made earlier stay. For the same reason, do not write the number of
an upstream pull request as `#N` in a description or comment here: a number
this fork does not have resolves to upstream's and links to it. Name its
tracking issue instead.

The issues are opened and updated on the daily run and on a run by hand, not
when a pull request merges. The workflow finds them by the
`upstream-tracking` label and by their first line, which names the branch.
If that label is removed or the first line edited, the workflow opens
another.

It only reads upstream, and the description there stays written for
upstream's readers.

### When upstream asks for changes

Nothing goes on `up/<type>/<theme>` before it is reviewed here. A push to it
updates the upstream pull request at once.

1. Put the new commits on `review/<type>/<theme>-N`, cut from
   `up/<type>/<theme>`.
2. Open a pull request from it into `main` with the `upstream` label, review
   and merge.
3. Fast-forward `up/<type>/<theme>` to the reviewed commit and push. The
   upstream pull request updates.

### When a group must be rebased

Rebase locally, review the result here as a pull request, then force-push
`up/<type>/<theme>`. The ruleset on `up/**` blocks force pushes, so this
needs a deliberate bypass.

### Building on a group under review

A change that needs a group upstream has not merged yet can be built on it:
cut `up/<type>/<theme>` from that group's branch instead of upstream's `main`.
The usual case is a fix whose test goes in a file that a group of tests adds.

Upstream compares a pull request with its own `main`. So the pull request for
such a branch shows the group's commits as well as the new ones, until the
group has merged and the branch is rebased. There are two ways to offer it:

- **Now.** The description says which group it builds on and that only the
  last commits are new. It names the group by its tracking issue here, as
  `#N`. In the link, `Fork upstream PR` replaces that number with the number
  of the upstream pull request the issue tracks, so upstream's readers get
  their own number. A branch built on a branch that is itself built on a
  group names each of them. The comment from `Fork upstream PR` lists the
  new commits separately.

  A group's issue exists from the time the group is merged here. `Fork
  upstream PR` accepts it once the group has been offered and `Fork upstream
  link` has run since: the next daily run, or a run by hand.

  Every `#N` in the description that is the number of such a tracking issue
  is replaced. Do not put a closing keyword such as `Fixes` or `Closes`
  before it: merging the pull request here would close the tracking issue.
  If an upstream issue the description refers to has the same number as one
  of those tracking issues, write the description for upstream by hand.
- **Once the group has merged upstream.** Do not use the link. When the group
  has merged, rebase the branch onto upstream's `main` and force-push it (the
  `up/**` ruleset needs a deliberate bypass). The branch has no upstream pull
  request yet, so the push reaches nobody. Open a new pull request here from
  it with the `upstream` label: merging that one posts a link that carries
  the new commits alone.

`Fork upstream PR` counts a branch as built on a group when it contains that
group's whole branch and upstream lacks those commits. It then refuses when:

- the group has not been offered upstream: offer it first
- upstream has merged or closed the group's pull request: rebase first
- a group has no tracking issue here yet
- the description does not mention each group's tracking issue as `#N`

It refuses any branch, built on a group or not, when:

- the branch is the same commit as a branch upstream already has a pull
  request from
- the branch carries some commits of a branch upstream has a pull request
  from, but not the whole branch. That branch moved after this one was cut
  from it: rebase onto it

When a branch shares commits in that way with a branch that has not been
offered upstream, the workflow cannot tell which of the two the commits
belong to. It posts the link, and the comment names the other branch.

Keep a group's branch until every branch built on it has been rebased. Both
workflows read what a branch is built on from the branches themselves, and
the comment that says a rebase is due cannot be made once the group's branch
is gone.

If upstream rewrites the group's commits when it merges them, as it has done
before, the branch still carries the old ones and its upstream pull request
keeps showing them. Rebase it onto upstream's `main` as in
[When a group must be rebased](#when-a-group-must-be-rebased). The tracking
issue for the branch gets a comment when this is due.

Every change to a group means rebasing each branch built on it, so build on a
group only when the change cannot stand on upstream's `main`.

## Syncing from upstream

`Fork sync` runs daily and can be run by hand. When upstream has new commits
it opens a pull request into `main`:

- **Clean merge:** the branch is the merge of upstream into `main`, so the
  required checks test the merged result. The pull request merges itself when
  they pass. If `main` or upstream moves first, the workflow replaces the pull
  request with a fresh one.
- **Upstream changed files under `.github/`:** the pull request waits and the
  run fails. Read the workflow changes, then merge by hand. Workflows on
  `main` can ask for the sync token, so these are never merged unread. If the
  test matrix changed, update the required check names in the `main` ruleset.
- **Conflict:** the branch is upstream's tip and the run fails. Fetch it,
  merge `main` into it locally, resolve, and push to the same branch. Then
  merge the pull request by hand.

Whenever a sync pull request needs a person, the run fails every day until it
is dealt with. A branch that a person has pushed to is never replaced, merged
or deleted by the workflow.

The run also fails once `main` has been more than three days behind upstream
with a sync pull request open, which catches an auto-merge that never
completes.

To pause syncing, disable the `Fork sync` workflow. Closing its pull request
is not enough: the next run opens another.

## Settings the workflows rely on

| Setting | Value |
|---|---|
| Default branch | `main`. The `fork-sync` environment releases its token to it alone. |
| Variable `FORK_UPSTREAM_REPO` | Upstream as `owner/name`. The fork workflows do nothing without it. |
| Environment `fork-sync` | Deployment branch `main` only. No reviewer. Secret `SYNC_TOKEN`. |
| Ruleset on `main` | Pull request required with 0 approvals, required status checks (upstream's CI plus `pr-label`), "require branches to be up to date" off, no force push, no deletion, no bypass. |
| Ruleset on `up/**` | Updates restricted to the owner, no force push, no deletion. |
| Merge methods | Merge commit only. |
| Allow auto-merge | On. |
| Automatically delete head branches | Off. |
| Workflow permissions | Read-only default token. Actions may not create or approve pull requests. |
| Allowed actions | GitHub-owned, plus the ones upstream's `ci.yml` uses. |
| Issues | On. `Fork upstream link` keeps its tracking issues there, and `Fork upstream PR` reads them. |
| Labels | `upstream` and `fork-only`. `Fork upstream link` creates `upstream-tracking` and `upstream-waiting` itself. |

There are no repository-level secrets. Pushes to any branch run upstream's
workflows, which could read them.

## The token

| Secret | Kind | Access |
|---|---|---|
| `SYNC_TOKEN` | Fine-grained, this repository only | Contents, Pull requests and Workflows: read and write |

It is the only stored credential, and it cannot reach any other repository.
It expires: a lapsed token shows up as a failed `Fork sync` run. To renew it,
create a new token with the same access and replace the secret in the
`fork-sync` environment.

## Limits

- `pr-label` skips pull requests from `sync/upstream-*` branches and from
  Dependabot. Any other pull request, including one opened by a person from
  another fork, needs a label.
- `pr-label` and `Fork upstream PR` run on `pull_request`, so they use the
  copy of their workflow file in the pull request. A pull request that edits
  `fork-pr-label.yml` or `fork-upstream-pr.yml` can change its own checks.
  Read any change to those files before merging. GitHub blocks
  `pull_request_target`, which would run them from `main`, on public
  repositories by default.
- `.github/CONTRIBUTING.md` and `CLAUDE.md` are fork-only today. If upstream
  adds a `CLAUDE.md`, the next sync conflicts on it. If upstream adds a root
  `CONTRIBUTING.md`, GitHub keeps showing this fork's `.github/` one.
- Group pull requests are checked on their own, as upstream will see them.
  The merged result on `main` is tested by the run that follows the merge.
- If upstream rewrites the history of its `main`, the sync does not notice
  and merges the rewritten commits alongside the old ones.
- The trailer check also refuses a genuine human co-author. Offer such a
  branch upstream by hand.
- After the upstream pull request is created, `Fork upstream link` only
  reports its state here. It does not check what upstream shows. The ruleset on
  `up/**` is what keeps unreviewed commits off the branch.
- `Fork upstream PR` and `Fork upstream link` read which group a branch is
  built on from the branches themselves. Once a group's branch is deleted,
  branches built on it are no longer recognised as such: `Fork upstream PR`
  offers one as an ordinary branch, with the group's old commits in its list.
- `Fork upstream link` takes the newest upstream pull request from a branch.
  It finds `review/` pull requests only when they are named
  `review/<type>/<theme>-N`.
- Scheduled workflows stop after 60 days without repository activity.
  Re-enable `Fork sync` and `Fork upstream link` from the Actions tab if that
  happens.
