# TODO — ansible-role-docker_nginx

Flagged while scaffolding the role (2026-12-09). Nothing here blocks the first commit.

* **CI has never run.** `.github/workflows/ci.yml` runs pre-commit, then one molecule job per
  platform (debian13, ubuntu2404, ubuntu2604) on ansible-core 2.20 and on the latest release. It
  triggers on pushes to `ansible-core-2.20` and manually, so the branch must be pushed to GitHub
  before anything runs. The scenario and testinfra suite were run locally only against the
  rendered files with the Docker tasks skipped, never under molecule itself. Expect to fix
  whatever the first CI run finds.
* **GitHub repository.** `meta/main.yml`'s `issue_tracker_url` is
  `https://github.com/basictheprogram/ansible-role-docker_nginx/issues`. The repository has to exist
  and be added as `origin` before the first push.
* **No Dependabot config.** The other Docker roles have `.github/dependabot.yml` to keep action
  versions and pre-commit hook pins current. Add one if wanted.
* **Molecule cannot start nginx.** The Docker tasks are tagged `molecule-notest`, so molecule
  checks only the rendered files. The configuration test and reload handlers and the health check
  have no automated coverage.
* **Platform set:** Debian trixie and Ubuntu noble, resolute. Ubuntu jammy was dropped on
  request and Debian bookworm is past its full-support window.
* **Open questions** carried from `DESIGN.md`: TLS handling, container hardening, replacing
  `nginx.conf`, and image digest pinning.
