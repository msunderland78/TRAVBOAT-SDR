# Deployment

The website foundation uses `compose.yaml`: NGINX gateway plus Python API, with
no USB access. The parent provides the private 9443 binding, TLS paths, source
policy, persistent paths and systemd startup. `Dockerfile.api` builds on ARM64;
`requirements.lock` contains exact Python dependency hashes, exported from
`uv.lock`. The gateway and Python base are pinned by digest. Do not use a floating
image or load GLOBAL.env into a build/container.

See [the runbook](../docs/operations/foundation.md) for installed paths, validation,
startup, accounts, backup/restore and certificate replacement. Only gateway/API
exist now; receiver and offline worker services remain separate later milestones.
Regenerate the production lock with `uv export --frozen --no-dev --no-emit-project
--format requirements-txt --output-file deployment/requirements.lock` after an
intentional dependency update, then rebuild and validate on BOATPI5.
