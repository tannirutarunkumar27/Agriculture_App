# Fallback ways to get commits out of an ephemeral Claude Code cloud session when `git push` returns 403, and making "push after every change" reliable

Research conventions: "TESTED" means I ran the command on git 2.43.0 in a sandbox (scratch repos, local file paths standing in for GitHub). "UNTESTED" means taken from docs or reasoning only. Network note: git-scm.com, www.kernel.org and docs.github.com were NOT reachable from this session (DNS failure; not on the allowed-domain list). Git man-page content therefore comes from the upstream source files on raw.githubusercontent.com (official git/git and github/docs repos, so primary sources) plus my own tests. Official Claude Code docs came from code.claude.com. The GitHub docs fetches were summarised by a small model, so quotes are paraphrases, not verbatim.

## 1. git bundle: create, verify, transfer, apply, push (and pitfalls)

### Takeaway
A bundle is a single file holding refs plus a packfile, so it can carry commits out of the container through any file channel and be fetched or cloned from locally. It is the best first fallback. Use an incremental bundle (`origin/main..branch`) for small files, a full bundle (`branch` alone) when the recipient has none of the history, and always name a branch rather than a bare hash.

### Cited Findings
- Synopsis: `git bundle create <file> <git-rev-list-args>`, `git bundle verify <file>`, `git bundle list-heads <file> [<refname>...]`, `git bundle unbundle <file> [<refname>...]`. — [git-bundle.adoc, git/git](https://raw.githubusercontent.com/git/git/master/Documentation/git-bundle.adoc)
- Each revision must be paired with a ref name (or use `--all`). A prerequisite can be written explicitly (`^master~10`) or as a range (`master~10..master`). Passing a raw commit hash instead of a named ref is refused ("Refusing to create empty bundle"). — [git-bundle.adoc](https://raw.githubusercontent.com/git/git/master/Documentation/git-bundle.adoc)
- A bundle made from a single revision (no exclusions) is self-contained and can be unbundled into any repository, including an empty one, or used to clone. A range `old..new` needs `old` and its history already in the destination. `git bundle verify` checks whether the recipient has the required prerequisite commits. — [git-bundle.adoc](https://raw.githubusercontent.com/git/git/master/Documentation/git-bundle.adoc)
- A bundle is a pack file plus a header listing refs. Bundles with exclusions are thin packs (smaller). Fetch, clone and ls-remote can read bundles; there is no way to push into one. — [git-bundle.adoc](https://raw.githubusercontent.com/git/git/master/Documentation/git-bundle.adoc)
- Official example, "transfer between machines without a direct connection": create a base bundle, clone from it on machine B, then later create an incremental bundle with `lastR2bundle..master`, retag, transfer, and `git pull` on B. Limits can be set by tag range, `--since=10.days`, or `-10`. A full backup is `git bundle create backup.bundle --all`, restored with `git clone backup.bundle <dir>`; it covers refs and commits only, not the index, working tree, stash, config or hooks. — [git-bundle.adoc](https://raw.githubusercontent.com/git/git/master/Documentation/git-bundle.adoc)
- The git-bundle page does not mention shallow repositories (so no official guidance fetched on that). — [git-bundle.adoc](https://raw.githubusercontent.com/git/git/master/Documentation/git-bundle.adoc)
- Claude Code itself uses bundles to send a local repo up to a cloud session (`claude --cloud`, `CCR_FORCE_BUNDLE=1`), which shows the mechanism is first-class for this product. Limit there: under 100 MB, at least one commit, untracked files excluded. — [Claude Code on the web](https://code.claude.com/docs/en/claude-code-on-the-web)

### Exact commands (all TESTED on git 2.43.0 unless marked)

In the cloud container (the repo with the unpushed commits; here the branch is `claude/wip` and `origin/main` is the last commit GitHub already has):

```bash
cd /path/to/repo
git fetch origin 2>/dev/null || true          # may fail if network/proxy blocks; origin/main ref may be stale, that is OK
git branch --show-current                      # confirm the branch name
# A. Incremental bundle (small; recipient must already have origin/main's commit)
git bundle create ../wip-incremental.bundle origin/main..claude/wip
# B. Self-contained bundle of the branch (recipient may have nothing)
git bundle create ../wip-full.bundle claude/wip
# C. Everything (all branches, tags, remote-tracking refs)
git bundle create ../all.bundle --all
# Inspect
git bundle list-heads ../wip-incremental.bundle
sha256sum ../wip-*.bundle                      # record checksums (see pitfall below)
```

On the user's laptop, inside their existing clone of the GitHub repo:

```bash
git bundle verify /path/wip-incremental.bundle
# "okay" + "The bundle requires this ref: <sha>" means your clone has the prerequisite.
# In an unrelated/empty repo it prints: "error: Repository lacks these prerequisite commits".

# Option 1 (recommended): fetch into a new local branch, then push
git fetch /path/wip-incremental.bundle claude/wip:claude/wip
git push -u origin claude/wip           # needs the user's own GitHub auth (gh auth login / SSH / PAT)
# Then open a PR: gh pr create --base main --head claude/wip   (UNTESTED here; standard gh usage)

# Option 2: merge directly into current branch
git pull /path/wip-incremental.bundle claude/wip     # UNTESTED (git pull from a path is documented to work with bundles as remotes)

# Option 3: brand-new clone from a full bundle, then re-point origin and push
git clone -b claude/wip /path/wip-full.bundle myrepo
cd myrepo
git remote set-url origin git@github.com:OWNER/REPO.git      # (or https URL)
git push -u origin claude/wip
# TESTED push of a bundle-derived clone to a bare repo: it succeeded but printed "fatal: expected 'acknowledgments', received 'packfile'" / "warning: push negotiation failed; proceeding anyway with push". This was benign in my test (local file transport); on real GitHub the message may differ. UNTESTED against GitHub.

# Option 4: unpack objects only, no ref changes
git bundle unbundle /path/wip-full.bundle      # prints refs; you then create branches yourself, e.g. git branch claude/wip <sha>
```

### Pitfalls observed or documented
- TESTED: `git fetch bundle claude/wip:claude/wip` fails with `fatal: refusing to fetch into branch 'refs/heads/claude/wip' checked out at ...` if that branch is currently checked out. Fix: check out another branch first, or fetch to a different name (`claude/wip:refs/heads/claude/wip-from-cloud`), or `git fetch --update-head-ok` (UNTESTED).
- TESTED: an incremental bundle verified in a repo that lacks the base commit fails with "Repository lacks these prerequisite commits" (exit non-zero). If the laptop clone is behind the cloud's base, `git fetch origin` there first; or send a full bundle.
- TESTED: `git bundle create x.bundle HEAD` on a branch works (bundle lists `HEAD` and ref is the branch tip); `HEAD` as the only ref in the bundle means the recipient gets no branch name, so prefer `git bundle create x.bundle claude/wip` (or `HEAD claude/wip`, which lists both). Docs say a raw commit hash is refused.
- TESTED: `git bundle verify` run outside any repo errors "need a repository to verify a bundle". Inside a repo, `verify` on a bundle I deliberately truncated to 600 bytes still printed "The bundle records a complete history" (it checks the header and prerequisites); `git bundle unbundle` on the same file failed with `fatal: early EOF / index-pack died`. Inference: `verify` is not a full integrity check; compare `sha256sum` before and after transfer, and treat a successful `fetch`/`unbundle` as the real test.
- TESTED, shallow clone: in a `--depth 1` clone, `git bundle create x.bundle origin/main..claude/wip` worked and fetched fine on a full clone that contained the base commit, and a full bundle of the branch also created without error. Inference: with shallow clones the safest bundle is the range from the (shallow-boundary) base commit to the branch, and the recipient needs that base commit. A full bundle of a shallow repo may omit history beyond the boundary, so do not treat it as self-contained (reasoning, not tested for failure on an empty repo).
- Bundles only carry committed work. Uncommitted and untracked files are not included (the Claude Code docs say the same about its own upload: untracked files excluded) — [Claude Code on the web](https://code.claude.com/docs/en/claude-code-on-the-web). Commit first, including WIP commits, then bundle.
- TESTED: bundle `--all` includes remote-tracking refs (`refs/remotes/origin/...`); fetching it brings extra refs only if you ask for them with a refspec, so prefer naming the branch.
- A bundle contains whole file contents of every included commit. If a secret was ever committed, it is in the bundle.

### Inferences
- The incremental bundle will usually be a few KB to a few MB, so it can be pasted/downloaded through whatever channel the web UI offers (see section 5 for what channels exist). If the file is binary and the channel is text only, base64 it: `base64 -w0 x.bundle > x.b64` and `base64 -d x.b64 > x.bundle` (UNTESTED here but standard coreutils).
- Because the cloud session cannot write to GitHub, the bundle must leave the container by some other route. I found no documented "download file" button for cloud sessions in the docs I fetched (see Gaps).

### Gaps
- Official git-scm.com/docs rendering was unreachable; I used the upstream `.adoc`, which can differ slightly from the rendered page for older git versions.
- I did not find an official statement about shallow clones and bundles; my notes above are from tests only.
- `git pull <bundle> <branch>` and `--update-head-ok` are UNTESTED.

## 2. git format-patch + git am, and git diff patches

### Takeaway
Patches are text, so they survive any copy/paste or download channel and keep commit messages and authorship (format-patch/am), but they carry no history graph and can fail to apply if the base differs. Use bundle first; use format-patch as the second option, plain `git diff --binary` only as last resort.

### Cited Findings
- `git format-patch` options: `-o <dir>` writes one file per commit; `--stdout` prints all commits as a single mbox; `--root` treats a single commit argument as a range and handles root commits; `--cover-letter`; `--base[=<commit>]` records base commit info at the end of the first message (`--base=auto` uses the merge base with upstream); `--no-binary` omits binary contents. — [git-format-patch.adoc](https://raw.githubusercontent.com/git/git/master/Documentation/git-format-patch.adoc)
- The doc fetched documents `--no-binary` and says patches made with it "cannot be applied properly" (only useful for review); it did not list a `--binary` option in what I extracted. — [git-format-patch.adoc](https://raw.githubusercontent.com/git/git/master/Documentation/git-format-patch.adoc)
- `git am [options] [<mbox>|<Maildir>...]` reads from files or stdin; author comes from `From:`, date from `Date:`, title from `Subject:` minus the `[PATCH]` tag. `-3/--3way` falls back to a three-way merge if the patch records blobs that exist locally. On failure it stops: resolve and `--continue`, or `--skip`, or `--abort` (restores original branch). `--committer-date-is-author-date` and `-s/--signoff` exist. `ORIG_HEAD` is set before applying. — [git-am.adoc](https://raw.githubusercontent.com/git/git/master/Documentation/git-am.adoc)
- format-patch doc: patches can be saved to a mailbox and applied with `git am`; example `git format-patch -k --stdout R1..R2 | git am -3 -k`. — [git-format-patch.adoc](https://raw.githubusercontent.com/git/git/master/Documentation/git-format-patch.adoc)

### Exact commands (TESTED unless marked)

```bash
# In the container: one file per commit (keeps messages + author)
git format-patch origin/main..claude/wip -o ../patches        # creates 0001-<subject>.patch ...
# Or one text file
git format-patch --stdout origin/main..claude/wip > ../all.mbox
# Include the base so the recipient can see which commit it applies on (UNTESTED)
git format-patch --base=origin/main origin/main..claude/wip -o ../patches

# On the laptop, on a branch based on the same main
git checkout main && git pull
git checkout -b claude/wip-from-patch
git am --3way ../patches/*.patch        # or: git am --3way < all.mbox
# On failure:
git am --abort          # TESTED: returns to the pre-am state
# or fix files, git add, then: git am --continue    (UNTESTED here)
git push -u origin claude/wip-from-patch
```

Plain diffs (loses commit boundaries/messages):

```bash
git diff origin/main..claude/wip --binary > ../changes.diff      # includes binary files (--binary TESTED to emit "GIT binary patch" style output in the diff header test)
git apply --index --3way ../changes.diff                          # on laptop; UNTESTED
# Uncommitted changes too:
git add -A && git diff --cached --binary > ../uncommitted.diff
```

TESTED detail: `git am --3way` applied two patches cleanly onto a branch at the same base, creating commits with original subjects. TESTED: when a patch conflicted with a different local commit on `c`, `am` stopped with the "run git am --continue / --skip / --abort" message and `--abort` restored the branch.

### Pros and cons (inference from the docs and tests)
- Pro: text-only; easy to paste in chat or issue; reviewable by eye; no base needed to read it.
- Pro: format-patch preserves author, date, message per commit. `git diff` does not.
- Con: no commit SHAs preserved (am re-creates commits with new hashes and a new committer), so history diverges from what the container had. Bundles preserve exact SHAs.
- Con: binary files need `git diff --binary` (not `format-patch --no-binary`); large data/models make patches huge; line-ending mangling by copy/paste channels can corrupt patches (the git-am doc has a `--keep-cr` option and the format-patch doc discusses mangled mail).
- Con: a patch that depends on a base the user does not have will not apply; `--base` helps diagnose.

### Gaps
- `--binary` on `format-patch` is not in the fetched doc excerpt; modern git emits binary patches in format-patch by default, but I did not confirm that from a primary source here (UNTESTED claim). `git diff --binary` is the explicit form.

## 3. Continuing locally with Claude Code: `--teleport`, "Open in CLI", `gh`

### Takeaway
Teleport loads the cloud session's conversation into your local terminal and checks out the session's branch, but it requires that branch to be already pushed to GitHub, so it does NOT rescue unpushed commits stranded in a 403-ing container. Uncommitted container state does not carry over. Use it only after the branch exists on the remote.

### Cited Findings
- Ways to pull a cloud session into the terminal: `claude --teleport` (picker) or `claude --teleport <session-id>`; `/teleport` or `/tp` inside a CLI session; `/tasks` then `t`; claude.ai/code "Open in > Terminal"; or `/teleport` typed inside the cloud session, which prints the exact `claude --teleport <session-id>` command. — [Claude Code on the web](https://code.claude.com/docs/en/claude-code-on-the-web)
- Requirements: clean git state (commit or stash), same repository (not a fork), "The branch from the cloud session must have been pushed to the remote", same claude.ai account. Needs claude.ai subscription auth, not an API key. — [Claude Code on the web](https://code.claude.com/docs/en/claude-code-on-the-web)
- The terminal gets its own copy of the session; new work there "stays local and doesn't appear in the cloud session". Compacted earlier messages are not copied. — [Claude Code on the web](https://code.claude.com/docs/en/claude-code-on-the-web)
- Handoff from the CLI is one-way (cloud to terminal); you cannot push an existing terminal session to the cloud. — [Claude Code on the web](https://code.claude.com/docs/en/claude-code-on-the-web)
- Cloud sessions end after inactivity and the VM is reclaimed; reopening provisions a fresh VM. Restored: conversation history. Not restored: shell commands, subagents, etc. The docs do not say that unpushed commits or the working tree on the old VM are restored. — [Claude Code on the web](https://code.claude.com/docs/en/claude-code-on-the-web)
- Diff view only shows pushed commits: "the list has pushed commits, but not changes made after the last push". — [Claude Code on the web](https://code.claude.com/docs/en/claude-code-on-the-web)
- `/web-setup` (terminal): reads `gh auth token`, sends it to Anthropic, stored encrypted with the claude.ai account; sessions can then reach any repo the token can reach, with no GitHub App install; warns if the token lacks the `workflow` scope (`gh auth refresh -s workflow`). If a browser connection already exists, `/web-setup` replaces it. — [Get started](https://code.claude.com/docs/en/web-quickstart)
- Private repos in a browser-connected setup need the Claude GitHub App installed on that repo; otherwise "No repositories appear" — [Get started](https://code.claude.com/docs/en/web-quickstart). This is a plausible root cause of a 403 push, but this note does not diagnose the user's actual error.
- GitHub proxy facts (the likely source of a session `git push` 403): in Anthropic-hosted environments all GitHub operations go through a proxy; "the git client inside the VM uses a scoped credential, which the proxy verifies and swaps for your actual GitHub token". The proxy rejects branch deletions and non-branch pushes (tags). It "doesn't limit which branches a push can update". For repositories not attached to the session, API requests get a 403 starting `GitHub access to ... is not enabled for this session`. GraphQL (`gh pr`, `gh issue`) gets a 403 starting `GitHub GraphQL is not available from Claude Code sessions`. — [Configure cloud environments](https://code.claude.com/docs/en/cloud-environments)
- Bundled-upload sessions: "Sessions created from a bundle can push back to a GitHub remote only when your GitHub connection has push access to that repository". — [Claude Code on the web](https://code.claude.com/docs/en/claude-code-on-the-web)
- `gh` on the user's machine: `gh auth login` (authentication), `gh repo view OWNER/REPO` to verify visibility, `gh auth refresh -s workflow` for the workflow scope; `/install-github-app` also requires `gh` signed in. — [Get started](https://code.claude.com/docs/en/web-quickstart), [GitHub Actions](https://code.claude.com/docs/en/github-actions)

### Exact commands
```bash
# After a branch exists on GitHub (e.g. pushed from laptop via bundle in section 1):
cd /path/to/local/clone            # must be a checkout of the same repo, clean tree
claude --teleport                  # pick the session; or: claude --teleport session_XXXX
# Or from the web UI: session menu -> Open in -> Terminal (copies the command)
```
After a bundle-based rescue, `gh pr create --base main --head claude/wip --fill` (UNTESTED here; standard `gh`) opens the PR from the laptop.

### Inferences
- Teleport is "bring the conversation to my machine", not "extract the commits". For stranded commits, do the bundle/patch route first, push from the laptop, then teleport (or start a new session) once the branch is on GitHub.
- Because teleport needs a pushed branch and a clean tree, the working-tree state of the dead VM (uncommitted files) is lost unless you commit and bundle it first.

### Gaps
- No documented mechanism found to download files or patches from a cloud session via the web UI ("Download patch" was not mentioned in the pages fetched). The docs describe "Create PR" and diff view, which both require a prior push.
- Whether `claude --teleport` can fetch a session branch that exists only inside the dead container: docs imply no (branch must be pushed).

## 4. Claude Code GitHub Action (`anthropics/claude-code-action`) and `/install-github-app`

### Takeaway
The Action runs Claude on GitHub-hosted runners with its own GitHub App token, so it does not use the cloud-session GitHub proxy at all. Mention `@claude` on an issue to get a branch and a PR link. It is a real alternative path, but it requires admin on the repo, an Anthropic secret stored in GitHub, and it only works for work done from scratch inside that workflow, not for rescuing commits already in a dead container.

### Cited Findings
- Setup paths: `/install-github-app` (quick) or manual. Both need admin access to the repository. The command works for github.com repos only. — [GitHub Actions docs](https://code.claude.com/docs/en/github-actions)
- Quick setup steps: `gh auth login`; run `claude` in the repo and `/install-github-app`; install the Claude GitHub App in the browser; choose workflows; choose a credential; confirm; Claude Code "pushes a branch with the workflow files" and opens a PR to create and merge to turn on workflows. The credential is saved as repo secret `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN`. — [GitHub Actions docs](https://code.claude.com/docs/en/github-actions)
- The Action relies on App permissions Contents (read/write), Issues (read/write), Pull requests (read/write). The official app's full set also includes Actions, Checks, Discussions, Workflows, Repository creation, etc.; installing means accepting all of them. A custom GitHub App with only the three is an option. — [GitHub Actions docs](https://code.claude.com/docs/en/github-actions)
- Secrets: `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN` (generated with `claude setup-token`). "Never commit API keys or OAuth tokens directly to your repository." — [GitHub Actions docs](https://code.claude.com/docs/en/github-actions)
- Workflow sample (from the docs): triggers on `issue_comment` and `pull_request_review_comment`, `if: contains(github.event.comment.body, '@claude')`, permissions `contents: write`, `pull-requests: write`, `issues: write`, `id-token: write`, `actions: read`; steps `actions/checkout@v6` and `anthropics/claude-code-action@v1` with `anthropic_api_key`. Mentions like `@claude implement this feature based on the issue description` produce replies as comments. — [GitHub Actions docs](https://code.claude.com/docs/en/github-actions)
- Triggering user must have write access; bots rejected unless in `allowed_bots`. — [GitHub Actions docs](https://code.claude.com/docs/en/github-actions), [Action security.md](https://raw.githubusercontent.com/anthropics/claude-code-action/main/docs/security.md)
- Branches/PRs: per security.md, runs on an issue commit to `issue-N`, runs on a PR commit to the PR branch (or `pr-N`); "Claude does not create PRs automatically. It provides a link, and the user must click the link and create the PR themselves." (note: this is from the action's own security doc; behaviour may differ by version). — [Action security.md](https://raw.githubusercontent.com/anthropics/claude-code-action/main/docs/security.md)
- Each run gets a short-lived token limited to the current repository; commits are unsigned by default (`use_commit_signing` optional). To forbid pushes use `--disallowedTools "Bash(git push:*)"`. "Do not use a personal access token." — [Action security.md](https://raw.githubusercontent.com/anthropics/claude-code-action/main/docs/security.md)
- Caveat: GitHub does not trigger workflows on commits made with the default `GITHUB_TOKEN`; if you pass `github_token: ${{ secrets.GITHUB_TOKEN }}` remove it so Claude authenticates as the Claude GitHub App. — [GitHub Actions docs](https://code.claude.com/docs/en/github-actions)
- Costs: consumes GitHub Actions minutes plus API tokens (or subscription usage with OAuth token). — [GitHub Actions docs](https://code.claude.com/docs/en/github-actions)
- Auto-fix in cloud sessions also needs the Claude GitHub App, which is a separate feature from the Action. — [Claude Code on the web](https://code.claude.com/docs/en/claude-code-on-the-web)

### Inferences
- The Action avoids the cloud-session proxy because the runner is GitHub-side and uses the app installation token. If the 403 was caused by the Claude GitHub App missing from the repo or lacking permission, the same root cause (app not installed/approved) will also block the Action; installing the app fixes both.
- The Action cannot read the dead container's commits. Pair it with the bundle route: push a branch from the laptop, then comment `@claude` on an issue or PR to continue work in GitHub.
- It requires the user to put a secret in GitHub repo settings (their own account UI), not in chat. That is the documented pattern and the safest.

### Gaps
- I did not verify the quick-setup flow end-to-end (cannot run `/install-github-app` here; it needs the user's browser and `gh`).
- Docs/security.md disagree slightly on branch naming wording; I did not find `claude/` branch naming for the Action in the sources fetched.

## 5. Fine-grained PAT or deploy key as a fallback; how credentials should be supplied

### Takeaway
A fine-grained PAT (Contents: read/write, single repo, short expiry) or a write-enabled deploy key works technically, but handing either to an agent session widens exposure, and Anthropic's documented design deliberately keeps GitHub credentials out of the VM (proxy-injected). Prefer: fix the GitHub connection (App install, `/web-setup`), or push from your own machine using a bundle. If you must supply a credential, use the environment's secret mechanism, never chat.

### Cited Findings
- Fine-grained tokens are recommended over classic; each is limited to one resource owner and chosen repositories; Contents set to read or write controls pushing; tokens must be treated "like passwords"; set an expiration; delete unused ones. Org owners can require approval (token stays pending, read-only on public resources, until approved). — [Managing PATs, github/docs](https://raw.githubusercontent.com/github/docs/main/content/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens.md)
- Fine-grained creation path: Settings > Developer settings > Personal access tokens > Fine-grained tokens > Generate new token; choose name, expiry, resource owner, "Only select repositories", Permissions > Contents read/write. — [Managing PATs](https://raw.githubusercontent.com/github/docs/main/content/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens.md)
- Fine-grained token limitations include not contributing to public repos where you are not a member and not accessing multiple orgs at once. — [Managing PATs](https://raw.githubusercontent.com/github/docs/main/content/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens.md)
- Deploy keys: SSH key for one repository; read-only by default, tick "Allow write access" to push; one key per repo; typically no passphrase and no expiry; tied to the repo, not a user, so it keeps working after the creator leaves. GitHub's page recommends GitHub App installation tokens (expire after 1 hour) for finer control. — [Managing deploy keys, github/docs](https://raw.githubusercontent.com/github/docs/main/content/authentication/connecting-to-github-with-ssh/managing-deploy-keys.md)
- Anthropic design: "git credentials and signing keys stay outside the sandbox, and a proxy authenticates on the session's behalf with scoped credentials". GitHub credentials "never enter a session's VM". — [Claude Code on the web](https://code.claude.com/docs/en/claude-code-on-the-web)
- Environment variables: "Anyone who uses the environment can read the values"; the docs warn against putting secrets in them and say in an Anthropic-hosted environment to use a network secret instead. A `GH_TOKEN`/`GITHUB_TOKEN` you set is "an ordinary environment variable, so anyone who uses the environment can read it". — [Configure cloud environments](https://code.claude.com/docs/en/cloud-environments)
- Network secrets: a key stored on the environment that the agent proxy adds to requests for hosts you list, so the key stays outside the VM; value cannot be viewed after saving; scoped to hosts. But "the agent proxy never attaches a secret you add to these requests: GitHub — the GitHub proxy authenticates requests to GitHub instead, so you don't need a network secret for it". — [Configure cloud environments](https://code.claude.com/docs/en/cloud-environments)
- Because the GitHub proxy rejects GraphQL regardless of credentials ("a `GH_TOKEN` you set gets the same 403"), putting your own PAT in the environment would not fix GraphQL-based `gh pr`/`gh issue` calls. — [Configure cloud environments](https://code.claude.com/docs/en/cloud-environments)
- Branch protection/rulesets are the documented way to limit which branches a push can update (the proxy does not). — [Configure cloud environments](https://code.claude.com/docs/en/cloud-environments)
- The Action's own guidance says not to use a PAT with it. — [Action security.md](https://raw.githubusercontent.com/anthropics/claude-code-action/main/docs/security.md)

### Inferences
- Whether a PAT set as `GH_TOKEN` or used in a remote URL could push around the proxy is not documented. The docs say git operations to GitHub go through the proxy with its own credential swap, and say network secrets do not apply to GitHub. So a PAT in the session may not even be used; treat "PAT in the environment" as unsupported/untested and not recommended.
- If a token must be used at all: fine-grained, one repo, Contents write only, 1 to 7 day expiry, branch ruleset blocking pushes to `main`, revoke immediately after. Put it in the environment's secret UI, never in chat, never in a file committed to the repo. (My recommendation, built from the cited GitHub guidance; not an Anthropic-documented path for GitHub pushes.)
- Pasting any token in chat: avoid. Chat content is retained in the session transcript and can be shared via session links (the docs describe sharing sessions), so a pasted secret is exposed beyond the VM. (The session-sharing page was not fetched; the sharing feature is mentioned in the web docs.)

### Gaps
- No Anthropic-documented approach for "push to GitHub using a user-supplied PAT" in cloud sessions was found; the documented route is the GitHub App or `/web-setup` connection.
- Session-sharing visibility and transcript retention for pasted secrets were not verified in a primary source.

## 6. GitHub web UI uploads, creating a repo from a bundle, Codespaces

### Takeaway
Web upload works for a handful of files but is clumsy and loses history. A bundle can seed a brand-new repo (clone, change remote, push). Codespaces is a reasonable intermediate (browser VS Code with terminal) but I did not verify its auth/push details from primary docs.

### Cited Findings
- GitHub web file upload: up to 100 files at once; browser uploads have a per-file size cap and command line allows larger files; beyond that Git LFS. The exact MB numbers were not rendered in the source I fetched. Commit branch choice appears in the flow. — [Adding a file to a repository, github/docs](https://raw.githubusercontent.com/github/docs/main/content/repositories/working-with-files/managing-files/adding-a-file-to-a-repository.md)
- Codespaces: "A codespace is a development environment that's hosted in the cloud", runs in a container on a VM, accessible from browser, VS Code or GitHub CLI; personal accounts get a monthly free quota. — [What are Codespaces, github/docs](https://raw.githubusercontent.com/github/docs/main/content/codespaces/about-codespaces/what-are-codespaces.md)

### Commands for seeding a repo from a bundle (TESTED against a local bare repo; UNTESTED against github.com)
```bash
git clone -b main full.bundle seeded        # or the branch name in the bundle
cd seeded
git remote set-url origin https://github.com/OWNER/NEWREPO.git   # create empty repo first (gh repo create OWNER/NEWREPO --private, UNTESTED)
git push -u origin --all
```
Using a Codespace as a relay (UNTESTED; reasoning only): open a codespace for the repo, upload the bundle by dragging it into the Explorer (VS Code web supports file drag/drop), then in the terminal `git fetch ./wip-incremental.bundle claude/wip:claude/wip && git push -u origin claude/wip`. Codespaces normally comes with repo-scoped credentials already configured, but that was not verified here.

### Inferences
- Web UI upload: only good for a few text files; it creates one commit with no history, loses authorship, and is limited by the per-file cap. Use a bundle on a machine with git when the history matters.
- The bundle-into-codespace trick is useful when the user has no local git: a Codespace gives a git terminal in the browser.

### Gaps
- Codespaces auth/push behaviour, drag-and-drop upload, and per-file web upload size numbers: not confirmed from the fetched sources.
- GitHub "Import repository" was not researched.

## 7. Making "push after every change" reliable; new-session checklist

### Takeaway
Treat the container as disposable: commit small and often, push a WIP branch after each commit, keep an off-container snapshot (bundle) at checkpoints, and verify the push actually reached the remote. Hooks can automate this, but a failing push must be loud, not silent.

### Cited Findings
- Hooks fire in cloud sessions as well as terminals; cloud sessions do not read the user's local `~/.claude/settings.json` (project `.claude/settings.json` in the repo is the route); `$CLAUDE_CODE_REMOTE` is `"true"` in remote web environments. — [Hooks reference](https://code.claude.com/docs/en/hooks)
- Hook events: `SessionStart`, `PostToolUse` (after a tool call succeeds), `Stop` (when Claude finishes responding), `SessionEnd`. `Stop` has no matcher; `PostToolUse` matcher `Bash` matches the Bash tool; a handler-level `if` like `"Bash(git *)"` can narrow it. Exit 0 = success; exit 2 on `PostToolUse` shows stderr to Claude (tool already ran), on `Stop` prevents Claude stopping and continues the conversation; other non-zero exits are non-blocking errors shown to the user. — [Hooks reference](https://code.claude.com/docs/en/hooks)
- Config shape (documented example uses `Edit|Write` with `"type": "command"`): `{"hooks":{"PostToolUse":[{"matcher":"Edit|Write","hooks":[{"type":"command","command":"/path/script.sh"}]}]}}`. A `Stop` or `Bash` variant is the same schema (the fetched summary labelled that variant as built from the schema, not copied). — [Hooks reference](https://code.claude.com/docs/en/hooks)
- Cloud environment time limits: setup scripts and SessionStart hooks have timeouts; the environment cache build target is roughly five minutes. — [Get started](https://code.claude.com/docs/en/web-quickstart), [Claude Code on the web](https://code.claude.com/docs/en/claude-code-on-the-web)
- Cloud sessions "stop after a period of inactivity and the session's VM is reclaimed"; background shell commands are not restored. — [Claude Code on the web](https://code.claude.com/docs/en/claude-code-on-the-web)
- Proxy: pushes of anything other than a branch (tags) and branch deletions are rejected; any branch may be updated, so use rulesets to protect `main`. — [Configure cloud environments](https://code.claude.com/docs/en/cloud-environments)

### Exact commands and snippets (UNTESTED as a whole; individual git commands standard)

Habit: after every commit, push a WIP branch and check the result:
```bash
git add -A && git commit -m "wip: <what changed>"
git push -u origin HEAD 2>&1 | tail -5      # always read the result; 403 means stop and snapshot instead
git ls-remote --heads origin "$(git branch --show-current)"   # confirm remote SHA == git rev-parse HEAD
```

Hook: push after a Stop event, snapshot a bundle if the push fails (example `.claude/hooks/on-stop.sh`; UNTESTED, adapt paths):
```bash
#!/usr/bin/env bash
# Runs when Claude finishes responding. Never block the session on a failed push.
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
branch=$(git branch --show-current); [ -z "$branch" ] && exit 0
git add -A && git commit -qm "wip: auto-checkpoint $(date -u +%FT%TZ)" 2>/dev/null
if ! git push -q -u origin "$branch" 2>/tmp/push.err; then
  mkdir -p .snapshots && git bundle create ".snapshots/$branch-$(date +%s).bundle" --all -q
  echo "PUSH FAILED; bundle saved in .snapshots/ (see /tmp/push.err)" >&2   # stderr shown to user
fi
exit 0
```
Register in the repo's `.claude/settings.json`:
```json
{ "hooks": { "Stop": [ { "hooks": [ { "type": "command", "command": "${CLAUDE_PROJECT_DIR}/.claude/hooks/on-stop.sh" } ] } ] } }
```
Notes: an auto-commit hook will commit everything, including unwanted files; add `.gitignore` entries and keep `.snapshots/` ignored. Do not use a git `post-commit` hook for network pushes: they are local hooks, not versioned in the repo by default (`.git/hooks` is not cloned) and would run on every commit including during rebases (reasoning, UNTESTED); a Claude Code hook in the repo's `.claude/settings.json` travels with the repo.

Periodic bundle snapshots: bundles written inside the container disappear with it. Keep them where the user can fetch them (no documented download location was found; see Gaps), or paste small bundles/patches through chat as base64 text as a last resort.

### Checklist: starting a NEW cloud session after access is fixed
1. Confirm GitHub access: for browser connection, the Claude GitHub App is installed on the owner/org and includes this repo ("No repositories appear" troubleshooting), or run `/web-setup` from a terminal with `gh` logged in. Verify with `gh repo view OWNER/REPO`. — [Get started](https://code.claude.com/docs/en/web-quickstart)
2. On the laptop, import the stranded work first: `git fetch /path/wip.bundle claude/wip:claude/wip` (or `git am`), then `git push -u origin claude/wip`. Check the branch on github.com.
3. Check branch protection/rulesets on `main` (the proxy does not restrict which branches are updated). — [Configure cloud environments](https://code.claude.com/docs/en/cloud-environments)
4. Start the new session from claude.ai/code with the repository selected and the base branch set to `claude/wip` (the docs say you can change the branch in the control after the repository selector). — [Get started](https://code.claude.com/docs/en/web-quickstart)
5. Alternatively from the terminal: push first, then `claude --cloud "..."`; the VM clones the remote branch, not your local checkout. — [Claude Code on the web](https://code.claude.com/docs/en/claude-code-on-the-web)
6. Smoke-test the push before real work: ask the session to `git commit --allow-empty -m "push test" && git push -u origin HEAD`, then confirm on GitHub.
7. Add the hook and a short instruction to `CLAUDE.md` ("commit and push a WIP branch after every change; if push fails, stop and report; never retry with credentials from chat").
8. Keep secrets out of chat: no PATs, no `.env` contents. Use the environment's network-secrets UI for non-GitHub API keys. — [Configure cloud environments](https://code.claude.com/docs/en/cloud-environments)

### Inferences
- "Push on every Stop" can create many noisy commits; squash WIP commits before merge (`git rebase -i` or squash-merge PR).
- Pushes are cheap and idempotent for a single WIP branch; the reliability problem is silent failure, hence the explicit remote-SHA check.
- If the 403 persists after step 1, bundle snapshots must continue to be exported manually; an in-container hook cannot fix an upstream authorization problem.

### Gaps
- No documented way found to download an arbitrary file (such as a bundle) from a cloud session through the web UI; the available channels I could confirm are copy/paste through the conversation and the diff view after a successful push.
- The `.claude/settings.json` Stop-hook example is built from the documented schema but not run in a cloud session.
- A post-commit git hook for pushing was not researched in a primary source.
