# Security Scan Report (systemkim1/systemkim1)

- **Repository**: `systemkim1/systemkim1`
- **Generated (UTC)**: `2026-12-27T11:24:56Z`
- **Branch / Ref**: `main`
- **Commit**: `d0ac749b5944965c832126dec94fddfa80240de8`
- **Workflow Run**: https://github.com/systemkim1/systemkim1/actions/runs/52100964107
- **Total Findings (deduplicated)**: **37**

## Severity Summary

| Severity | Count |
| --- | ---: |
| CRITICAL | 0 |
| HIGH | 7 |
| MEDIUM | 26 |
| LOW | 2 |
| NEGLIGIBLE | 2 |
| INFO | 0 |
| UNKNOWN | 0 |

## Tool Summary

| Tool | Count |
| --- | ---: |
| grype-upstream | 30 |
| trivy-installed | 7 |

## Findings (Top 100)

| Severity | Tool | ID | Target | Fix / Action |
| --- | --- | --- | --- | --- |
| HIGH | grype-upstream | `CVE-2026-154739` | `Conda / native / libsqlite@3.55.0` |  |
| HIGH | grype-upstream | `CVE-2026-154740` | `Conda / native / libsqlite@3.55.0` |  |
| HIGH | grype-upstream | `CVE-2026-3441` | `Conda / native / ld_impl_linux-64@2.46.1` |  |
| HIGH | grype-upstream | `CVE-2026-3442` | `Conda / native / ld_impl_linux-64@2.46.1` |  |
| HIGH | grype-upstream | `CVE-2026-53613` | `Conda / native / libuuid@2.42.4` |  |
| HIGH | grype-upstream | `CVE-2026-85091` | `Conda / native / libzlib@1.3.2` | 1.4 |
| HIGH | trivy-installed | `CVE-2026-115563` | `Conda / Python / mcp@1.29.0` | 2.2.0, 1.30.0 |
| MEDIUM | grype-upstream | `CVE-2023-4039` | `Conda / native / libgcc@16.2.0` | 2023-09-12 |
| MEDIUM | grype-upstream | `CVE-2023-4039` | `Conda / native / libgomp@16.2.0` | 2023-09-12 |
| MEDIUM | grype-upstream | `CVE-2025-12781` | `Conda / native / python@3.12.16` | 3.13.10, 3.14.1, 3.15.0a2 |
| MEDIUM | grype-upstream | `CVE-2025-15366` | `Conda / native / python@3.12.16` | 3.13.15, 3.14.7, 3.15.0a6 |
| MEDIUM | grype-upstream | `CVE-2025-15367` | `Conda / native / python@3.12.16` | 3.15.0a6 |
| MEDIUM | grype-upstream | `CVE-2026-107784` | `Conda / native / python@3.12.16` | 3.16.0 |
| MEDIUM | grype-upstream | `CVE-2026-115559` | `Conda / native / python@3.12.16` | 3.16.0 |
| MEDIUM | grype-upstream | `CVE-2026-115791` | `Conda / native / python@3.12.16` | 3.16.0 |
| MEDIUM | grype-upstream | `CVE-2026-116566` | `Conda / native / python@3.12.16` | 3.16.0 |
| MEDIUM | grype-upstream | `CVE-2026-124249` | `Conda / native / python@3.12.16` | 3.14.11, 3.15.3, 3.16.0a2 |
| MEDIUM | grype-upstream | `CVE-2026-147483` | `Conda / native / python@3.12.16` | 3.16.0 |
| MEDIUM | grype-upstream | `CVE-2026-152923` | `Conda / native / libsqlite@3.55.0` |  |
| MEDIUM | grype-upstream | `CVE-2026-154741` | `Conda / native / libsqlite@3.55.0` |  |
| MEDIUM | grype-upstream | `CVE-2026-154742` | `Conda / native / libsqlite@3.55.0` |  |
| MEDIUM | grype-upstream | `CVE-2026-3184` | `Conda / native / libuuid@2.42.4` |  |
| MEDIUM | grype-upstream | `CVE-2026-3446` | `Conda / native / python@3.12.16` | 3.13.13, 3.14.4, 3.15.0a8 |
| MEDIUM | grype-upstream | `CVE-2026-4647` | `Conda / native / ld_impl_linux-64@2.46.1` |  |
| MEDIUM | grype-upstream | `CVE-2026-6019` | `Conda / native / python@3.12.16` | 3.13.14, 3.14.5rc1, 3.15.0b1 |
| MEDIUM | grype-upstream | `CVE-2026-6844` | `Conda / native / ld_impl_linux-64@2.46.1` |  |
| MEDIUM | grype-upstream | `CVE-2026-6845` | `Conda / native / ld_impl_linux-64@2.46.1` |  |
| MEDIUM | trivy-installed | `CVE-2026-116684` | `Conda / Python / mcp@1.29.0` | 2.2.0, 1.30.0 |
| MEDIUM | trivy-installed | `CVE-2026-116685` | `Conda / Python / mcp@1.29.0` | 2.2.0, 1.30.0 |
| MEDIUM | trivy-installed | `CVE-2026-116686` | `Conda / Python / mcp@1.29.0` | 2.2.0, 1.30.0 |
| MEDIUM | trivy-installed | `CVE-2026-132276` | `Conda / Python / wcmatch@8.5.2` | 11.2 |
| MEDIUM | trivy-installed | `CVE-2026-141598` | `Conda / Python / wcmatch@8.5.2` | 13.0.0 |
| MEDIUM | trivy-installed | `CVE-2026-59951` | `Conda / Python / mcp@1.29.0` | 1.30.0, 2.2.0 |
| LOW | grype-upstream | `CVE-2026-103995` | `Conda / native / python@3.12.16` | 3.16.0 |
| LOW | grype-upstream | `CVE-2026-16052` | `Conda / native / python@3.12.16` | 3.16.0 |
| NEGLIGIBLE | grype-upstream | `CVE-2026-19552` | `Conda / native / python@3.12.16` | 3.16.0a2 |
| NEGLIGIBLE | grype-upstream | `CVE-2026-3479` | `Conda / native / python@3.12.16` | 3.13.13, 3.14.4, 3.15.0a8 |
