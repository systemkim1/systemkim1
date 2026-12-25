# Security Scan Report (systemkim1/systemkim1)

- **Repository**: `systemkim1/systemkim1`
- **Generated (UTC)**: `2026-12-25T03:19:32Z`
- **Branch / Ref**: `main`
- **Commit**: `b715b98eeec017ced5622b9526ae373d68ab1c22`
- **Workflow Run**: https://github.com/systemkim1/systemkim1/actions/runs/51715925657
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
| HIGH | semgrep | `yaml.github-actions.security.run-shell-injection.run-shell-injection` | `.github/workflows/synopsys-io.yml:1270` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/python-app.yml:21` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/python-app.yml:23` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/python-package-conda.yml:12` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/python-package-conda.yml:14` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:64` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:1217` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:1222` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:1322` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:1330` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:1338` |  |
| MEDIUM | semgrep | `yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag` | `.github/workflows/synopsys-io.yml:1345` |  |
