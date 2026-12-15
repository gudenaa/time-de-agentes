# Auditing a whole system

Use it when the request is the system, not a change. It is big work: agree on the scope first.

## 1. Agree
- What is included: code, database, cloud, server, CI/CD? Which environments? What stays out?
- What is the user's biggest concern? Start with that.
- Large system: split by service or module, one at a time, and join at the end. Say beforehand that it will cost more.

## 2. Map
Before looking for flaws, draw what exists:
- entries (routes, screens, webhooks, queues, scheduled jobs), separated into public, with login and administrative;
- where personal data, money and secrets live;
- external services and what each one receives;
- **how the project protects**: where it checks login, profile, owner and input. That is the pattern; the flaw usually lies in whoever departs from it.

Build a table of routes × protection. The line that stands out from its siblings is the first suspect.

## 3. Search
1. Run `scripts/scan.py` with `--history`.
2. Apply the change-mode checks to the entries: first the public ones and those that touch money or personal data, then the rest.
3. Read in `threats.md` the sections for what the map showed.
4. Found a confirmed flaw? Search for **the same error in the rest of the project**. It rarely comes alone.
5. See whether two small flaws, together, become a big one.
6. Apply the lists below only to what exists.

### Cloud
- Broad permission (`*` on action and resource); a service with more access than it uses; a fixed key in place of temporary access; a root account without a second factor.
- Storage accidentally public; a database copy in an open location; encryption and versions on critical data.
- Database, cache and admin ports open to the internet.
- A secret in an infrastructure file or in the Terraform state.
- Audit log on and kept where an intruder cannot delete it. Spending alert.

### Server
- Access by key, with no password and no direct `root`; only the ports in use; updates up to date.
- Service with its own user, with no privilege. Admin panel off the internet.

### Container
- Image of a fixed, maintained version, no `root`, no secret in `ENV`, `ARG` or an old layer.
- No `privileged` and no Docker socket mounted. `.dockerignore` with `.env` and `.git`.
- Kubernetes: minimal permission per service, restricted network between services, secret outside the manifest.

### CI/CD
- Secret in the CI vault, never in the file nor printed in the log.
- Outside code (fork PR) does not run with access to secrets. Watch `pull_request_target`.
- Title, branch or comment used directly inside a command.
- Minimal token permission; third-party actions pinned by commit; release with approval.

### Recovery
- Is there a backup, separate from the system, and has anyone tested restoring it?
- Could you tell who did what if something happened yesterday?

## 4. Confirm and report
Try to knock down each finding, as in change mode. The report comes in fix order: first what is serious **and** quick to resolve.
