# Security Scan Report (systemkim1/systemkim1)

- **Repository**: `systemkim1/systemkim1`
- **Generated (UTC)**: `2026-12-24T14:45:45Z`
- **Branch / Ref**: `main`
- **Commit**: `ef686120e2cd0781b0782a3fd62870d8271a70db`
- **Workflow Run**: https://github.com/systemkim1/systemkim1/actions/runs/51607528445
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
| HIGH | semgrep | `yaml.github-actions.security.run-shell-injection.run-shell-injection` | `.github/workflows/synopsys-io.yml:1032` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/python-app.yml:21` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/python-app.yml:23` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/python-package-conda.yml:12` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/python-package-conda.yml:14` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:62` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:979` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:984` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:1068` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:1076` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:1084` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:1091` |  |
