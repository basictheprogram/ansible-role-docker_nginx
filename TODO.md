# TODO — ansible-role-docker_nginx

Flagged while scaffolding the role (2026-12-09), updated after the first green CI run.

* **CI is green.** `.github/workflows/ci.yml` runs pre-commit, then one molecule job per platform
  (debian13, ubuntu2404, ubuntu2604) on ansible-core 2.20 and on the latest release. All seven jobs
  passed on commit `289edcc`. It triggers on pushes to `ansible-core-2.20` and manually, not on
  pull requests.
* **CI does not check the nginx configuration syntax.** Molecule only checks the rendered files,
  because the Docker tasks are tagged `molecule-notest`, so a `docker_nginx_conf_d` file with a
  syntax error passes CI. It is caught only on a host, where the Reload nginx handler runs
  `nginx -t` before reloading. A CI step that renders the role's `conf.d` and runs `nginx -t`
  against it in an nginx container would close this.
* **Molecule cannot start nginx.** The container start, the reload handlers and the health check
  have no automated coverage.
* **Dependabot** (`.github/dependabot.yml`) updates the GitHub Actions versions and the pre-commit
  hook pins weekly. It does not update Docker images: the nginx image tag lives in
  `defaults/main.yml` and `templates/compose.yml.j2`, and the molecule images in
  `molecule/default/molecule.yml`, none of which Dependabot reads. The default tag, `stable`, is a
  floating tag anyway. See the image digest pinning question below.
* **Platform set:** Debian trixie and Ubuntu noble, resolute. Ubuntu jammy was dropped on
  request and Debian bookworm is past its full-support window.
* **Open questions** carried from `DESIGN.md`: TLS handling, container hardening, replacing
  `nginx.conf`, and image digest pinning.
