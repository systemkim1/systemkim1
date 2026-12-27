# Workflow Batch Migration Report

- **Generated (UTC)**: `2026-12-27T08:36:02Z`
- **Scanned**: **3** | **Modified**: **1** | **Warnings**: **1**
- **Backup Dir**: `security-reports/migrations/backups/2026-12-27_083602`

| File | Status | Changes | Warnings |
| --- | --- | ---: | ---: |
| `.github/workflows/python-app.yml` | OK | 0 | 0 |
| `.github/workflows/python-package-conda.yml` | MODIFIED | 2 | 0 |
| `.github/workflows/synopsys-io.yml` | WARN | 0 | 1 |

### `.github/workflows/python-package-conda.yml`
- Updated `actions/checkout@v3` → `actions/checkout@v7` (Upgrade checkout action to v7)
- Updated `actions/setup-python@v3` → `actions/setup-python@v7` (Upgrade setup-python action to v7)

### `.github/workflows/synopsys-io.yml`
- **Warning**: Unreplaced template placeholder detected ({{PROJECT_NAME}} / {{PROJECT_VERSION}}).
