# Security Scan Report (systemkim1/systemkim1)

- **Repository**: `systemkim1/systemkim1`
- **Generated (UTC)**: `2026-12-24T14:41:42Z`
- **Branch / Ref**: `main`
- **Commit**: `079caef4a9ffce3a63db0bc9f3c99eb905de8420`
- **Workflow Run**: https://github.com/systemkim1/systemkim1/actions/runs/51606849225
- **Total Findings (deduplicated)**: **12**

## Severity Summary

| Severity | Count |
| --- | ---: |
| CRITICAL | 0 |
| HIGH | 1 |
| MEDIUM | 11 |
| LOW | 0 |
| INFO | 0 |
| UNKNOWN | 0 |

## Tool Summary

| Tool | Count |
| --- | ---: |
| semgrep | 12 |

## Findings (Top 100)

| Severity | Tool | ID | Target | Fix / Action |
| --- | --- | --- | --- | --- |
| HIGH | semgrep | `yaml.github-actions.security.run-shell-injection.run-shell-injection` | `.github/workflows/synopsys-io.yml:909` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/python-app.yml:21` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/python-app.yml:23` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/python-package-conda.yml:12` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/python-package-conda.yml:14` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:61` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:862` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:867` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:941` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:949` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:957` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:964` |  |
