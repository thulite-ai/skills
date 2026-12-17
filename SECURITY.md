# Security Policy

Thulite Technologies welcomes responsible reports of security issues in our skill manifests, validation scripts, or documented command recipes.

## Reporting a Vulnerability

- **Preferred:** Open a private [GitHub Security Advisory](https://github.com/thulite-ai/skills/security/advisories/new).
- **Email:** Send details to `contact@thulite.ca` with `SECURITY` in the subject line.
- **Policy:** [https://thulite.ca/security](https://thulite.ca/security)

We aim to acknowledge reports within seven days and support the latest published release. All release commits and tags are signed with SSH (`gpg.format = ssh`).

## Scope Note

This repository contains documentation, Markdown Agent Skills, and static validation scripts only — no compiled binaries, hooks, or executable MCP servers are auto-run on plugin installation. Always inspect and verify third-party commands before running them against sensitive workspaces.
