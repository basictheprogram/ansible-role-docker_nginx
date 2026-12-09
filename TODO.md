# TODO — ansible-role-docker_nginx

Flagged while scaffolding the role (2026-12-09), updated after the first green CI run.

* **CI is green.** `.github/workflows/ci.yml` runs pre-commit, then one molecule job per platform
  (debian13, ubuntu2404, ubuntu2604) on ansible-core 2.20 and on the latest release. All seven jobs
  passed on commit `289edcc`. It triggers on pushes to and pull requests against `ansible-core-2.20`, and
  manually.
* **CI does not check the nginx configuration syntax.** Molecule only checks the rendered files,
  because the Docker tasks are tagged `molecule-notest`, so a `docker_nginx_conf_d` file with a
  syntax error passes CI. It is caught only on a host, where the Reload nginx handler runs
  `nginx -t` before reloading. A CI step that renders the role's `conf.d` and runs `nginx -t`
  against it in an nginx container would close this.
* **Molecule cannot start nginx.** The container start, the reload handlers and the health check
  have no automated coverage.
* **Dependabot** (`.github/dependabot.yml`) updates the GitHub Actions versions and the pre-commit
  hook pins weekly, and the nginx image's patch version through `.github/docker-pins/Dockerfile`,
  because it cannot read `defaults/main.yml`. CI fails a pull request where the Dockerfile tag and
  `docker_nginx_version` differ, so each image bump needs the default updated in the same pull
  request. Minor and major bumps are ignored: an odd minor version is a mainline release. The
  molecule images in `molecule/default/molecule.yml` are floating `latest` tags and are not
  covered.
* **Platform set:** Debian trixie and Ubuntu noble, resolute. Ubuntu jammy was dropped on
  request and Debian bookworm is past its full-support window.
* **Open questions** carried from `DESIGN.md`: TLS handling, container hardening, replacing
  `nginx.conf`, and image digest pinning.
