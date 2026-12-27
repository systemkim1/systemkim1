# Security Scan Report (systemkim1/systemkim1)

- **Repository**: `systemkim1/systemkim1`
- **Generated (UTC)**: `2026-12-27T13:10:16Z`
- **Branch / Ref**: `main`
- **Commit**: `1b70fd638507163cccad0789138ea66776ead0fe`
- **Workflow Run**: https://github.com/systemkim1/systemkim1/actions/runs/52113200815
- **Total Findings (deduplicated)**: **27**

## Severity Summary

| Severity | Count |
| --- | ---: |
| CRITICAL | 0 |
| HIGH | 6 |
| MEDIUM | 18 |
| LOW | 2 |
| NEGLIGIBLE | 1 |
| INFO | 0 |
| UNKNOWN | 0 |

## Tool Summary

| Tool | Count |
| --- | ---: |
| grype-upstream | 23 |
| semgrep | 4 |

## Findings (Top 100)

| Severity | Tool | ID | Target | Fix / Action |
| --- | --- | --- | --- | --- |
| HIGH | grype-upstream | `CVE-2026-154739` | `Conda / native / libsqlite@3.55.0` |  |
| HIGH | grype-upstream | `CVE-2026-154740` | `Conda / native / libsqlite@3.55.0` |  |
| HIGH | grype-upstream | `CVE-2026-3441` | `Conda / native / ld_impl_linux-64@2.46.1` |  |
| HIGH | grype-upstream | `CVE-2026-3442` | `Conda / native / ld_impl_linux-64@2.46.1` |  |
| HIGH | grype-upstream | `CVE-2026-53613` | `Conda / native / libuuid@2.42.4` |  |
| HIGH | grype-upstream | `CVE-2026-85091` | `Conda / native / libzlib@1.3.2` | 1.4 |
| MEDIUM | grype-upstream | `CVE-2023-4039` | `Conda / native / libgcc@16.2.0` | 2023-09-12 |
| MEDIUM | grype-upstream | `CVE-2023-4039` | `Conda / native / libgomp@16.2.0` | 2023-09-12 |
| MEDIUM | grype-upstream | `CVE-2026-107784` | `Conda / native / python@3.15.3` | 3.16.0 |
| MEDIUM | grype-upstream | `CVE-2026-115559` | `Conda / native / python@3.15.3` | 3.16.0 |
| MEDIUM | grype-upstream | `CVE-2026-115791` | `Conda / native / python@3.15.3` | 3.16.0 |
| MEDIUM | grype-upstream | `CVE-2026-116566` | `Conda / native / python@3.15.3` | 3.16.0 |
| MEDIUM | grype-upstream | `CVE-2026-147483` | `Conda / native / python@3.15.3` | 3.16.0 |
| MEDIUM | grype-upstream | `CVE-2026-152923` | `Conda / native / libsqlite@3.55.0` |  |
| MEDIUM | grype-upstream | `CVE-2026-154741` | `Conda / native / libsqlite@3.55.0` |  |
| MEDIUM | grype-upstream | `CVE-2026-154742` | `Conda / native / libsqlite@3.55.0` |  |
| MEDIUM | grype-upstream | `CVE-2026-3184` | `Conda / native / libuuid@2.42.4` |  |
| MEDIUM | grype-upstream | `CVE-2026-4647` | `Conda / native / ld_impl_linux-64@2.46.1` |  |
| MEDIUM | grype-upstream | `CVE-2026-6844` | `Conda / native / ld_impl_linux-64@2.46.1` |  |
| MEDIUM | grype-upstream | `CVE-2026-6845` | `Conda / native / ld_impl_linux-64@2.46.1` |  |
| MEDIUM | semgrep | `package_managers.dependabot.dependabot-missing-cooldown.dependabot-missing-cooldown` | `.github/dependabot.yml:3` |  |
| MEDIUM | semgrep | `package_managers.dependabot.dependabot-missing-cooldown.dependabot-missing-cooldown` | `.github/dependabot.yml:11` |  |
| MEDIUM | semgrep | `package_managers.dependabot.dependabot-missing-cooldown.dependabot-missing-cooldown` | `.github/dependabot.yml:22` |  |
| MEDIUM | semgrep | `package_managers.dependabot.dependabot-missing-cooldown.dependabot-missing-cooldown` | `.github/dependabot.yml:30` |  |
| LOW | grype-upstream | `CVE-2026-103995` | `Conda / native / python@3.15.3` | 3.16.0 |
| LOW | grype-upstream | `CVE-2026-16052` | `Conda / native / python@3.15.3` | 3.16.0 |
| NEGLIGIBLE | grype-upstream | `CVE-2026-19552` | `Conda / native / python@3.15.3` | 3.16.0a2 |
