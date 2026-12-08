# How this fork works

This repository is a fork that is run in its own right. Its `main` takes
merges regardless of what upstream does. Changes meant for upstream are
reviewed here first and offered upstream afterwards.

Fork-only files are new files (`.github/workflows/fork-*.yml` and this page).
Upstream's own files are not edited for fork purposes, so syncs do not
conflict on them.

## Branches

| Branch | Purpose |
|---|---|
| `main` | The branch that is run. Changes arrive by pull request, merged with a merge commit. |
| `up/<theme>` | A group of related changes for upstream. Cut from upstream's `main`, linear, no merge commits. Kept until upstream closes its pull request. |
| `review/<theme>-N` | Follow-up commits for a group, reviewed here before they reach `up/<theme>`. |
| `sync/upstream-<sha>` | Made by the sync workflow. Deleted by it once finished. |

## Offering a group upstream

1. Cut `up/<theme>` from upstream's `main` and add the commits. Commits carry
   no tool attribution.
2. Open a pull request into `main` here. Write the description for upstream's
   readers, following upstream's template, and include a visible line starting
   `AI disclosure:` that says which tool was used and to what extent.
   Upstream's `AI_POLICY.md` requires this.
3. Review and merge it (merge commit).
4. Add the `upstream` label when it should be sent. Before or after merging
   both work.
5. `Fork upstream PR` checks the branch and waits for approval. Read the job
   summary, which shows the commits, title and description that will be sent,
   then approve. It opens the upstream pull request and comments the link here.

The workflow refuses when:

- the branch has moved since the merge
- the branch contains a merge commit
- its changes are already upstream, or conflict with upstream
- upstream already has a pull request from the branch, open or closed
- the disclosure line is missing, empty, or hidden in an HTML comment
- a commit carries a `Co-authored-by:` or `Assisted-by:` trailer, or the
  words "generated with"
- the branch, title, description or label changed while the run waited for
  approval

If the label does not start the workflow, run it by hand from the Actions tab
with the pull request number.

### Approving

The approval releases a token that can write to every public repository the
account can write to. Before approving, check that the run is for the
workflow `Fork upstream PR` (`.github/workflows/fork-upstream-pr.yml`) and
that the summary is what you reviewed. Reject anything else that asks for the
`upstream-pr` environment.

### When upstream asks for changes

Nothing goes on `up/<theme>` before it is reviewed here. A push to it updates
the upstream pull request at once.

1. Put the new commits on `review/<theme>-N`, cut from `up/<theme>`.
2. Open a pull request from it into `main`, review and merge.
3. Fast-forward `up/<theme>` to the reviewed commit and push. The upstream
   pull request updates.

### When a group must be rebased

Rebase locally, review the result here as a pull request, then force-push
`up/<theme>`. The ruleset on `up/**` blocks force pushes, so this needs a
deliberate bypass.

Groups are not stacked. A group that needs another group's changes waits
until that one is merged upstream, then is cut from the new upstream `main`.

## Syncing from upstream

`Fork sync` runs daily and can be run by hand. When upstream has new commits
it opens a pull request into `main`:

- **Clean merge:** the branch is the merge of upstream into `main`, so the
  required checks test the merged result. The pull request merges itself when
  they pass. If `main` or upstream moves first, the workflow replaces the pull
  request with a fresh one.
- **Upstream changed files under `.github/`:** the pull request waits and the
  run fails. Read the workflow changes, then merge by hand. Workflows on
  `main` can ask for the tokens, so these are never merged unread. If the test
  matrix changed, update the required check names in the `main` ruleset.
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
| Default branch | `main`. Both environments release their token to it alone. |
| Variable `FORK_UPSTREAM_REPO` | Upstream as `owner/name`. Both workflows do nothing without it. |
| Variable `UPSTREAM_PR_DRY_RUN` | Anything but `false` makes `Fork upstream PR` print what it would do and stop. |
| Environment `fork-sync` | Deployment branch `main` only. No reviewer. Secret `SYNC_TOKEN`. |
| Environment `upstream-pr` | Deployment branch `main` only. Required reviewer. Secret `UPSTREAM_PR_TOKEN`. |
| Ruleset on `main` | Pull request required with 0 approvals, required status checks, "require branches to be up to date" off, no force push, no deletion, no bypass. |
| Ruleset on `up/**` | Updates restricted to the owner, no force push, no deletion. |
| Merge methods | Merge commit only. |
| Allow auto-merge | On. |
| Automatically delete head branches | Off. |
| Workflow permissions | Read-only default token. Actions may not create or approve pull requests. |
| Allowed actions | GitHub-owned, plus the ones upstream's `ci.yml` uses. |
| Label | `upstream` |

There are no repository-level secrets. Pushes to `sync/*` and `up/*` run
upstream's workflows, which could read them.

## Tokens

| Secret | Kind | Access |
|---|---|---|
| `SYNC_TOKEN` | Fine-grained, this repository only | Contents, Pull requests and Workflows: read and write |
| `UPSTREAM_PR_TOKEN` | Classic | `public_repo` only |

Both expire. A lapsed `SYNC_TOKEN` shows up as a failed `Fork sync` run. To
renew either, create a new token with the same access and replace the secret
in its environment.

## Limits

- Group pull requests are checked on their own, as upstream will see them.
  The merged result on `main` is tested by the run that follows the merge.
- If upstream rewrites the history of its `main`, the sync does not notice
  and merges the rewritten commits alongside the old ones.
- The trailer check also refuses a genuine human co-author. Offer such a
  branch upstream by hand.
- Scheduled workflows stop after 60 days without repository activity.
  Re-enable `Fork sync` from the Actions tab if that happens.
