# Official Anthropic documentation: GitHub access for Claude Code on the web (cloud sessions) and why a push can be refused

Scope and method. Only official Anthropic sources are used (code.claude.com/docs, claude.com/docs, support.claude.com, plus github.com/anthropics issues, which are labelled as user reports, not documentation). Retrieved 2026-12-01. Pages fetched in full via WebFetch/curl (".md" versions of code.claude.com pages): claude-code-on-the-web, web-quickstart, cloud-environments, claude-projects, errors, network-config, admin-setup, routines, plus claude.com/docs/connectors/github, claude.com/docs/claude-tag/admins/configure-github, claude.com/docs/claude-tag/admins/troubleshooting and support.claude.com article 10167454 ("Use the GitHub integration"). code.claude.com pages show no explicit page dates; they reference CLI versions up to about v2.1.328 (so they are current for late 2026). The support article shows only "Updated today".

Important caveats up front:
- The exact error string "Claude doesn't have GitHub access to <owner>/<repo> for your organization. An org admin can install the Claude GitHub App at https://github.com/apps/claude/installations/select_target, or reconnect GitHub from claude.ai settings" was NOT found verbatim in any official page I could open. The URL `installations/select_target` also does not appear in any fetched official page (official pages use `https://github.com/apps/claude/installations/new` or `https://github.com/apps/claude`). The closest official text is the Projects error quoted under Q1.
- No official page I opened documents a "Check repository status" control (see Q5). The only mention of it is a WebSearch summary, which I could not confirm.
- No official page documents a way to refresh GitHub access inside an already-running cloud session (see Q2).

## Q1. Account connection (OAuth / GitHub proxy) vs installing the Claude GitHub App: which is needed for push vs read?

### Takeaway
Official docs describe two grant methods. Browser onboarding connects your GitHub account (sign-in/authorization), which alone lets a session clone public repos; a private repo needs the Claude GitHub App installed on its owner account/org with the repo included. The alternative `/web-setup` sends your local `gh` token and reaches any repo that token can reach with no App install. Docs never state "App = push, OAuth = read" as a split; they state the App is required for private repos on the browser-connected path, and that bundled-repo sessions can push only if the GitHub connection has push access.

### Cited Findings
- Two documented methods. "GitHub App": authorize the Claude GitHub App in web onboarding; repos reachable = "Any public repository, and private repositories that the Claude GitHub App is installed on". "/web-setup": send local `gh` CLI token; repos reachable = "Any repository your `gh` token can access, whether or not the Claude GitHub App is installed". — [Use Claude Code in the cloud, GitHub authentication options](https://code.claude.com/docs/en/claude-code-on-the-web)
- Browser path detail: "With this connection, a session can clone any public repository, but can work in a private repository only when the Claude GitHub App is installed on it. Install the Claude GitHub App on each GitHub account or organization whose private repositories you want to use. On a GitHub organization, an organization owner may need to approve the installation." — [Get started, Connect GitHub](https://code.claude.com/docs/en/web-quickstart)
- Troubleshooting: private repo appears only "when the Claude GitHub App is installed on the account or organization that owns it and the installation's repository access includes it"; fix: install it there "or ask an organization owner to install or approve it". — [Get started, No repositories appear](https://code.claude.com/docs/en/web-quickstart)
- `/web-setup` stores the `gh` token encrypted with your claude.ai account; "A cloud session you start yourself can then access any repository that token can access, with no Claude GitHub App installation. Threads in a project still need the Claude GitHub App." If you already connected via browser, `/web-setup` "replaces that connection for your cloud sessions". — [Get started, Connect from your terminal](https://code.claude.com/docs/en/web-quickstart)
- `/web-setup` token missing the `workflow` scope: "GitHub can reject some pushes made with that token, such as pushes that change GitHub Actions workflow files"; fix `gh auth refresh -s workflow`, rerun `/web-setup`. — [Get started, Troubleshoot setup](https://code.claude.com/docs/en/web-quickstart)
- Features that depend on the App being installed on the repo: Auto-fix, and Projects threads (whichever connection method was used). — [Use Claude Code in the cloud](https://code.claude.com/docs/en/claude-code-on-the-web)
- Credentials stay server-side: "In Anthropic-hosted environments, your GitHub credentials stay encrypted on Anthropic's servers and never enter a session's VM. GitHub operations from the VM go through the GitHub proxy, which attaches the credential on the server side." — [Use Claude Code in the cloud](https://code.claude.com/docs/en/claude-code-on-the-web)
- Bundled-local-repo sessions (no clone from GitHub): "Sessions created from a bundle can push back to a GitHub remote only when your GitHub connection has push access to that repository". `claude --cloud` bundles the local repo when the repo has no remote "or from a github.com repository that the Claude GitHub App isn't installed on". — [Use Claude Code in the cloud, Send local repositories without GitHub](https://code.claude.com/docs/en/claude-code-on-the-web)
- Closest official wording to the user's error (Projects feature, not a plain session): "Couldn't start the session — Claude doesn't have GitHub access to this project's repository", reported "when the Claude GitHub App isn't installed on that repository, is suspended, or isn't linked to the GitHub account you connected." Fix: click the offered button ("Install on GitHub" or "Select repositories"); otherwise follow Set up GitHub access; then ask Claude "to start a new thread for the same work". — [Projects, Repository access errors](https://code.claude.com/docs/en/claude-projects)
- Projects "Set up GitHub access": connect account once; "the Claude GitHub App is installed once per repository, or once for a whole GitHub organization if you give it all repositories"; "On a repository owned by a GitHub organization, only an organization owner can complete the install; if you aren't one, GitHub sends the owner an install request and the project can't use the repository until they approve it."; if SAML SSO enforced, "reconnect GitHub and authorize the Claude app for that organization". If repo still missing, check github.com/settings/installations, "confirm the repository is listed under Repository access". The projects page also lists a "Check again" button. — [Projects, Set up GitHub access](https://code.claude.com/docs/en/claude-projects)
- Team/Enterprise: an Owner must turn on the GitHub connector (Organization settings > Connectors) or users see "GitHub access is required for Claude Code cloud sessions"; separate optional "Quick setup" toggle (Organization settings > Claude Code) hides the App install prompt and enables `/web-setup`. — [Get started](https://code.claude.com/docs/en/web-quickstart); [Use Claude Code in the cloud](https://code.claude.com/docs/en/claude-code-on-the-web)
- Member connection links GitHub accounts the member owns "where the Claude GitHub App is already installed" to the Claude org; Owners see them at Organization settings > Git providers (claude.ai/admin-settings/source-control). Rows can show "Not linked". An Owner can restrict linkable accounts. — [Admin setup, Connected GitHub accounts](https://code.claude.com/docs/en/admin-setup)
- Claude Tag admin docs (same App, shared Git providers page): linking requires being both a GitHub org owner and a Claude Owner; statuses "Connected", "Not linked", "Needs permissions" (pending request awaiting GitHub org owner; "Review permissions"), "Authorize SSO"; SSO-hidden orgs counted in a note under the table; one connection serves Claude Code and Claude Tag. — [Claude Tag, Configure GitHub access](https://claude.com/docs/claude-tag/admins/configure-github)
- Claude Tag troubleshooting: "if Claude reports a repository isn't available, isn't configured, or returned a 403, check the installation, since the app's repository selection is upstream of the grant in Claude." (Tag-specific, but same App.) — [Claude Tag troubleshooting](https://claude.com/docs/claude-tag/admins/troubleshooting)
- Chat GitHub integration (separate product surface, read-only repo content in chats/projects): private repo without access shows "Claude cannot access that resource..."; the link opens the App install page where you can "allow Claude access to all of your repositories or only to specific ones" or request access from org admins. Note: "If you want Claude to edit code, run commands, and open pull requests... see Claude Code." — [GitHub integration (claude.com/docs)](https://claude.com/docs/connectors/github)
- SSO/OAuth-grant on GitHub side: "each user must separately authorize the Claude app for that organization"; github.com/settings/applications > Claude > "Grant" next to org (button says "Request" if admin approval needed); "Disconnecting and reconnecting GitHub in your Claude settings won't fix this." Org owners can check Settings > Third-party Access > GitHub Apps. ZDR orgs cannot link the App ("a restriction of ZDR, not a GitHub permissions problem"). — [Support: Use the GitHub integration](https://support.claude.com/en/articles/10167454-use-the-github-integration) (fetch summary; page shows only "Updated today")
- Errors page (CLI-launch flows, v2.1.248+/v2.1.268+) distinguishing causes: "Your connected GitHub account can't see <owner>/<repo> — usually the Claude GitHub app isn't installed on <owner> or wasn't granted this repo (web-connected accounts need it for private repos), or a different GitHub account is connected. To fix: run /web-setup ... or install the app at https://github.com/apps/claude/installations/new"; "GitHub isn't connected to your Claude account..." (fix: `/web-setup` or https://claude.ai/connect-github, wait a minute). Errors page also notes before v2.1.268 the "GitHub App check" message wrongly suggested install, which "neither connects a GitHub account". — [Error reference](https://code.claude.com/docs/en/errors)
- Org policy blockers with exact messages and fixes: IP allowlist ("Add Claude's IP ranges to your GitHub allowlist"; GitHub Enterprise Cloud orgs should enable IP allow list inheritance for installed GitHub Apps and add Anthropic outbound IPs); SSO ("Disconnect and reconnect GitHub on the Connectors page in Claude on the web, click Authorize next to your organization"); Entra ID Conditional Access. — [Error reference](https://code.claude.com/docs/en/errors); [Network config, GitHub allow lists](https://code.claude.com/docs/en/network-config)
- ZDR/HIPAA orgs cannot use cloud sessions or `/web-setup`; CMEK orgs cannot start cloud sessions. — [Use Claude Code in the cloud](https://code.claude.com/docs/en/claude-code-on-the-web)

### Inferences
- A pure "account connected" state (sign-in OAuth only, App not installed on the repo owner or repo not in the installation's selection) is the documented state in which a private repo is unusable/unreachable; the error in the task text is consistent with App-not-installed/not-granted, suspended, or not linked to the connected account (these three are the documented causes of the Projects variant). Whether a plain (non-Project) cloud session can clone but not push in this state is not documented; the docs just say private repos work "only when the Claude GitHub App is installed".
- The `/web-setup` path is the documented bypass: it needs no App on the repo (gh token with push rights), but is hidden on Team/Enterprise unless Quick setup is on, and does not work for Projects or Auto-fix.

### Gaps
- No official page states which of the two (OAuth connection vs App) is responsible for push specifically vs clone; no documentation of the OAuth scopes requested during browser onboarding.
- Exact error text and the `installations/select_target` URL not found in any official page opened (could be from a UI string not in docs).

## Q2. How does the git proxy authorize pushes; are credentials/repos fixed at session start; can access be refreshed in a running session?

### Takeaway
Official docs: all GitHub operations go through a dedicated GitHub proxy; the VM holds only a scoped credential that the proxy verifies and swaps for your real token. API requests are limited to "repositories attached to the session". Docs do not say when the credential/repo scope is minted or whether it is re-evaluated in a running session, and give no refresh mechanism; the documented remedy in the Projects flow is to start a new thread/session after fixing access.

### Cited Findings
- "In Anthropic-hosted environments, all GitHub operations go through a dedicated proxy that keeps your real GitHub credentials outside the session's VM, independent of the environment's access level." Git credentials: "the git client inside the VM uses a scoped credential, which the proxy verifies and swaps for your actual GitHub token." — [Cloud environments, GitHub proxy](https://code.claude.com/docs/en/cloud-environments#github-proxy)
- Repository scope: "the proxy serves GitHub API requests for the repositories attached to the session. An API request for another repository gets a 403 whose message starts with `GitHub access to` and contains `is not enabled for this session`." Archive downloads of non-attached repos (even public) get the same 403. — [Cloud environments, GitHub proxy](https://code.claude.com/docs/en/cloud-environments#github-proxy)
- GraphQL is blocked: 403 "GitHub GraphQL is not available from Claude Code sessions" (so `gh pr`, `gh issue` fail; use `gh api repos/{owner}/{repo}/...`); applies "regardless of the credentials you supply, so a `GH_TOKEN` you set gets the same 403". `GH_TOKEN`/`GITHUB_TOKEN` read as placeholder `proxy-injected` when proxy handles auth. — [Cloud environments, GitHub proxy / Work with GitHub issues and pull requests](https://code.claude.com/docs/en/cloud-environments)
- GitHub traffic is independent of the network allowlist ("GitHub traffic ... don't go through this allowlist"), so network access level "None"/"Limited" does not explain a GitHub 403. — [Cloud environments, Access levels](https://code.claude.com/docs/en/cloud-environments)
- Network secrets are never attached to GitHub requests; "the GitHub proxy authenticates requests to GitHub instead". — [Cloud environments, Network secrets](https://code.claude.com/docs/en/cloud-environments)
- Env var edits do not apply to a running session: "an existing session ... keeps the values it last read until its VM is next restored or rebuilt"; network-access changes do apply to existing sessions within ~1 minute (but this is for the allowlist, not GitHub, which bypasses it). — [Cloud environments](https://code.claude.com/docs/en/cloud-environments)
- Documented fix pattern after repairing access: Projects page says to "ask Claude in the project conversation to start a new thread for the same work"; Claude Tag docs say "After granting a repository, start a fresh thread" and "a new thread picks up every configuration change". — [Projects](https://code.claude.com/docs/en/claude-projects); [Claude Tag configure GitHub](https://claude.com/docs/claude-tag/admins/configure-github); [Claude Tag troubleshooting](https://claude.com/docs/claude-tag/admins/troubleshooting)
- Scheduled tasks: if the GitHub connection is missing/expired, runs are skipped for up to 72 hours; after reconnecting within that window the task resumes on its own. — [Scheduled tasks](https://code.claude.com/docs/en/routines)
- Reconnect lag: errors page says rerun a minute after connecting ("allow a minute after connecting"); disconnecting GitHub at claude.ai/customize/connectors "deletes the GitHub credentials your cloud sessions use ... so cloud sessions lose GitHub access until you connect again." — [Error reference](https://code.claude.com/docs/en/errors); [Get started, Remove the /web-setup token](https://code.claude.com/docs/en/web-quickstart)

### Inferences
- Because the credential is server-side and the proxy checks "repositories attached to the session", an existing session most plausibly keeps the attachment set it started with, and the safe, documented route is a new session/thread after fixing the App/installation (inference, not stated). The docs describe no "refresh GitHub access" command for a running cloud session.
- Reconnecting GitHub deletes/replaces stored credentials and takes about a minute to propagate; a running session may continue to fail until access propagates or a new session is started (inference).

### Gaps
- No official statement on when the scoped git credential is minted, its lifetime, or whether the proxy re-reads installation state mid-session.
- No official doc of a refresh/re-auth action inside a running cloud session.

## Q3. Documented branch rules for pushes from cloud sessions; force-push and other branches

### Takeaway
The current official GitHub-proxy docs say the proxy rejects branch deletions and pushes of anything that is not a branch (e.g., tags) and "doesn't limit which branches a push can update"; branch restrictions are meant to be implemented with GitHub branch protection/rulesets. The scheduled-tasks page states the default behavior of pushing to a `claude/`-prefixed branch unless the prompt says otherwise. Force-push is not mentioned in the pages opened.

### Cited Findings
- "Push restrictions: the proxy rejects branch deletions and pushes of anything other than a branch, such as a tag. It doesn't limit which branches a push can update. To do that, use branch protection rules or rulesets on GitHub." — [Cloud environments, GitHub proxy](https://code.claude.com/docs/en/cloud-environments#github-proxy)
- "Claude pushes its work to a branch prefixed with `claude/` unless your prompt directs it to push to another branch. To control which branches a run can push to, use branch protection rules or rulesets on GitHub. For runs on Anthropic-managed infrastructure ... GitHub applies them to the GitHub access you connected, so a rule that access can bypass doesn't block a run's push." (scheduled tasks/routines section) — [Scheduled tasks, Repositories and branch permissions](https://code.claude.com/docs/en/routines)
- Interactive sessions: "Each task gets its own session and its own branch"; Claude "pushes its branch to GitHub" at a stopping point. — [Get started](https://code.claude.com/docs/en/web-quickstart)
- Diff view shows only pushed commits; unpushed changes are missing until Claude commits and pushes. — [Use Claude Code in the cloud, Troubleshoot a missing file](https://code.claude.com/docs/en/claude-code-on-the-web)
- User reports (NOT documentation; github.com/anthropics/claude-code issues surfaced by search, snippets only): issue #24535 "Allow pushing to the task-assigned branch, not just claude/* branches"; #69611 "Session proxy blocks pushes to the target branch specified at session launch"; #58141 "Routine push to main returns HTTP 403 from git proxy despite 'Allow unrestricted branch pushes' being enabled". These report 403 from the proxy for non-`claude/` branches; the search summary says an older docs version said the proxy restricted pushes to the current working branch. — [#24535](https://github.com/anthropics/claude-code/issues/24535); [#69611](https://github.com/anthropics/claude-code/issues/69611); [#58141](https://github.com/anthropics/claude-code/issues/58141) (search summary only; pages not opened)
- Related: workflow-file pushes can be rejected if the `/web-setup` token lacks `workflow` scope. — [Get started](https://code.claude.com/docs/en/web-quickstart)

### Inferences
- A 403 on push to a non-`claude/` branch is, per current docs, not an intended proxy restriction, but multiple user reports contradict that for some session types (conflict between docs and issues; unresolved here). A repo-level branch protection/ruleset that the connected GitHub identity cannot bypass would also yield refusal from GitHub itself.
- The user's error text is about GitHub access to the repository (installation/connection), which is a different class from branch-rule refusals.

### Gaps
- No official statement on force-push (whether `--force` to a `claude/*` branch is allowed) in pages opened.
- The "Allow unrestricted branch pushes" setting named in issue #58141 was not found in the official docs I fetched.

## Q4. Prerequisites: repository selection, All vs Only select, org owner approval, SSO, private vs public, forks

### Takeaway
Docs: private repos need the App installed on the owner account/org with the repo within the installation's repository access (all or selected); org installs need an org owner; SAML-SSO orgs need per-user authorization; public repos can be cloned without the App; ZDR/HIPAA/CMEK orgs are excluded. Forks: only a teleport rule is documented.

### Cited Findings
- Repo must be within the installation: "the installation's repository access includes it" (web-quickstart troubleshooting); Projects: install "once per repository, or once for a whole GitHub organization if you give it all repositories". — [Get started](https://code.claude.com/docs/en/web-quickstart); [Projects](https://code.claude.com/docs/en/claude-projects)
- Choice of "all of your repositories or only specific ones" appears at the App install step; Claude Tag admins can choose "Every repository in" an account which "also covers repositories created in it later". — [GitHub integration](https://claude.com/docs/connectors/github); [Claude Tag configure GitHub](https://claude.com/docs/claude-tag/admins/configure-github)
- Org owner approval: "On a GitHub organization, an organization owner may need to approve the installation"; non-owners trigger a GitHub install request and the repo is unusable until approved; Tag docs: a pending request shows "Needs permissions". — [Get started](https://code.claude.com/docs/en/web-quickstart); [Projects](https://code.claude.com/docs/en/claude-projects); [Claude Tag configure GitHub](https://claude.com/docs/claude-tag/admins/configure-github)
- SSO: per-user authorization of the Claude app for each SAML org; "A fresh connection doesn't automatically authorize organizations that require SSO"; repo picker may show a banner when SSO filters repos. — [Support article](https://support.claude.com/en/articles/10167454-use-the-github-integration) (fetch summary)
- Public repos: cloneable via the browser connection with no App. Private: needs App (browser path) or `gh` token access (`/web-setup`). — [Get started](https://code.claude.com/docs/en/web-quickstart)
- GitHub Enterprise Server is supported on Team/Enterprise (own app per instance); GHES behind a firewall needs Anthropic outbound IPs allowed; Anthropic doesn't clone non-GitHub hosts for push (bundles can't push back to GitLab/Bitbucket remotes). — [Use Claude Code in the cloud, Limitations](https://code.claude.com/docs/en/claude-code-on-the-web); [Network config](https://code.claude.com/docs/en/network-config)
- Teleport (not push) requires the same repository, "not a fork". — [Use Claude Code in the cloud, Teleport requirements](https://code.claude.com/docs/en/claude-code-on-the-web)
- Admin can restrict linkable GitHub accounts ("Only allowed accounts can be linked"), so an unapproved org stays "Not linked". — [Admin setup](https://code.claude.com/docs/en/admin-setup)

### Inferences
- A repo created after an installation of "Only select repositories" is not covered until it is added to the installation (inferred from "installation's repository access includes it").

### Gaps
- No official page found on pushing to forks from cloud sessions or on fork-based PR workflows.
- No official statement on org-level "Third-party application access policy" (OAuth) vs GitHub App installation beyond the support article's SSO/"Request" text.

## Q5. "Check repository status" / equivalent diagnostics in claude.ai settings

### Takeaway
I could not confirm any official page describing a "Check repository status" control. Official docs describe other diagnostics: a "Check again" button in the Projects dialog, the Git providers admin page statuses, and CLI preflight errors.

### Cited Findings
- Projects: the New project dialog "names the missing step and link[s] to where you finish it. Finish the step there, then click Check again if the dialog offers it"; then verify the repo under Repository access at github.com/settings/installations. — [Projects, Set up GitHub access](https://code.claude.com/docs/en/claude-projects)
- Git providers page (claude.ai/admin-settings/source-control; Owner role required): table statuses **Connected**, **Not linked**, **Needs permissions** (+ **Review permissions**), **Authorize SSO**, "Not the GitHub owner? Send instructions" > "Copy message"; "Enable GitHub integration" if connector off. — [Admin setup](https://code.claude.com/docs/en/admin-setup); [Claude Tag configure GitHub](https://claude.com/docs/claude-tag/admins/configure-github)
- Connector page for GitHub: claude.ai/customize/connectors (disconnect/connect); claude.ai/connect-github for connecting. — [Error reference](https://code.claude.com/docs/en/errors); [Get started](https://code.claude.com/docs/en/web-quickstart)
- Search-result summary (NOT confirmed on the page I fetched): a "Step 3: Check repository status" in a "GitHub Integration panel" where "Claude checks whether it has access", and "Without the Claude GitHub App, Claude can read public repositories but can't make code changes ... can't push changes or open a pull request". The fetched support article 10167454 and claude.com GitHub integration page did NOT contain these strings, so treat as unverified (search summary only). Likely belongs to a Desktop/Code onboarding article not opened.

### Inferences
- If the "Check repository status" step exists in Desktop/web onboarding, it presumably tests whether the App covers the selected repo, but this is unconfirmed.

### Gaps
- Official page and meaning of results for "Check repository status" not found.

## Q6. Documented limitations, known issues and troubleshooting for cloud sessions

### Takeaway
The cloud docs have a Troubleshooting and Limitations section; push-specific content is thin (proxy push restrictions and GitHub-scope 403s). Network policy matters little for GitHub because GitHub traffic bypasses the allowlist.

### Cited Findings
- Limitations: rate limits shared with other usage; time limits; "repository cloning in Anthropic-hosted environments and pull request creation require GitHub"; GitLab/Bitbucket can be sent as a local bundle (`CCR_FORCE_BUNDLE=1`) but "the session can't push results back to that remote". — [Use Claude Code in the cloud, Limitations](https://code.claude.com/docs/en/claude-code-on-the-web)
- Troubleshooting entries: Session creation failed (check status.claude.com, confirm GitHub connection via "No repositories appear"), Branch is not on GitHub, Environment expired (VM reclaimed after inactivity; conversation restored, background commands not), Unable to get organization UUID (needs claude.ai sign-in). — [Use Claude Code in the cloud, Troubleshooting](https://code.claude.com/docs/en/claude-code-on-the-web)
- Proxy 403s: `GitHub access to ... is not enabled for this session` (repo not attached), `GitHub GraphQL is not available from Claude Code sessions`. — [Cloud environments, GitHub proxy](https://code.claude.com/docs/en/cloud-environments#github-proxy)
- Environment network levels: Default environment uses Limited access; setup-script timeouts ~5 minutes; GitHub excluded from allowlist. — [Cloud environments](https://code.claude.com/docs/en/cloud-environments)
- Preflight message: "The GitHub App preflight failed transiently (network or service hiccup) — retry in a moment to start from GitHub instead". — [Error reference](https://code.claude.com/docs/en/errors)
- Plan/role requirements: cloud sessions need Pro/Max/Ultra/Team or Enterprise premium/Chat + Claude Code seat, and a role with the cloud sessions permission under custom roles; `allow_remote_sessions` org policy. — [Use Claude Code in the cloud](https://code.claude.com/docs/en/claude-code-on-the-web)
- User-reported (not documentation): GitHub issues describe reconnect only reaching OAuth "Authorize" and never the App "Install" step (claudeissues mirror of anthropics/claude-code issues 85661, 84285, 59732 "No repos match despite Claude GitHub App installed"). — search summary only: [claudeissues.com 85661](https://claudeissues.com/issue/85661-bug-github-app-reinstall-required-after-claude-ai-reconnect-silently-fails-reins); [claudeissues.com 84285](https://claudeissues.com/issue/84285-bug-github-connector-reconnect-only-reaches-oauth-authorize-never-reaches-app-in)

### Inferences
- The reported "reconnect doesn't install the App" pattern matches the docs' separation between account connection and App installation (reconnecting claude.ai settings does not install the App); the only documented install route is github.com/apps/claude/installations/new.

### Gaps
- No documented troubleshooting section specifically titled for push 403/refused push in cloud sessions.

## Q7. Documented ways to move work out of a session when push fails

### Takeaway
Documented: teleport (`claude --teleport`, `/teleport`, "Open in > Terminal"), Create PR from the Changes card, diff view and comments, and bundling. All teleport/PR flows assume a branch was pushed; docs describe no patch/zip download for an unpushable session.

### Cited Findings
- Teleport options: `claude --teleport` (picker) or `claude --teleport <session-id>`; `/teleport` or `/tp`; `/tasks` then `t`; claude.ai/code session menu "Open in > Terminal"; inside the cloud session type `/teleport` to get the exact command. — [Use Claude Code in the cloud, Continue a cloud session in your terminal](https://code.claude.com/docs/en/claude-code-on-the-web)
- Teleport requirements: clean git state; same repository (not a fork); "Branch available: The branch from the cloud session must have been pushed to the remote"; same claude.ai account; requires claude.ai subscription auth. If `was not checked out`, run the git commands it prints. The terminal gets its own copy; new work stays local. — [Use Claude Code in the cloud, Teleport requirements](https://code.claude.com/docs/en/claude-code-on-the-web)
- Create PR: Changes card > Create PR (or Create draft PR) after Claude pushes a branch; PR creation requires GitHub. — [Get started, Review and iterate](https://code.claude.com/docs/en/web-quickstart)
- Follow-up from CLI: `claude -p "message" --cloud <session-id>` queues a message into an existing session (e.g., ask it to retry the push). — [Use Claude Code in the cloud, Send follow-ups](https://code.claude.com/docs/en/claude-code-on-the-web)
- Remote Control as alternative: run Claude locally and monitor from browser/phone. — [Get started](https://code.claude.com/docs/en/web-quickstart)
- Conversation continuity: after environment expiry, reopening the session restores conversation history but not background shell work. — [Use Claude Code in the cloud, Environment expired](https://code.claude.com/docs/en/claude-code-on-the-web)

### Inferences
- Because teleport needs a pushed branch, an unpushable session's un-pushed commits live only in the VM; the documented levers are to fix access and have Claude retry in-session or via `--cloud <session-id>`, or ask Claude to output the diff/patch in chat and apply locally (the latter is my suggestion, not a documented feature).

### Gaps
- No official documentation of downloading a patch/branch bundle or zip from a cloud session.
- No documented export for un-pushed commits.
