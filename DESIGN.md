# Design: realtime.docker_nginx

## Goal

Run the official `nginx` Docker image on a host with a small, predictable interface: some
`conf.d` files, some ports, and the image tag. The role is the first cut and is meant to be
iterated on.

## What the role manages

* The Docker networks nginx joins
* `{{ docker_nginx_compose_dir }}/conf.d/*.conf`
* `{{ docker_nginx_compose_dir }}/compose.yml`
* The compose project, through `community.docker.docker_compose_v2`
* A configuration test and graceful reload when a `conf.d` file changes

## What it does not manage

* Docker itself.
* TLS certificates. Mount them with `docker_nginx_volumes` and reference them from `docker_nginx_conf_d`.
* `nginx.conf` itself, `stream` (TCP/UDP) configuration, and static content. All of these can be
  supplied as extra volumes.
* A firewall. Docker-published ports bypass ufw, so restrict the published port on the host or
  the network.

## Decisions

1. **Compose, not `docker_container`.** A compose file is easy to inspect on the host and to run
   by hand, and `docker_compose_v2` recreates the container when the file changes.
2. **The role owns `conf.d`.** It is mounted over the image's own directory, so the image's
   default server is replaced. Files the role does not list are removed, because nginx loads every
   `*.conf` and a leftover file would keep being served.
3. **Config changes reload, not restart.** A changed `conf.d` file is not part of the compose file,
   so it triggers `nginx -t` followed by `nginx -s reload`. `nginx -s reload` exits 0 even when the
   new configuration is invalid, so the test runs first. Compose recreating the container already
   loads the new files, so the reload is skipped then.
4. **Pass-through for ports, volumes, env and labels.** Each is rendered as written, so the role
   needs no change for a new mapping or mount.
5. **An exact image tag from the stable line.** A deploy is reproducible, and with
   `pull: missing` a host keeps its image until the tag changes, so upgrades are explicit.
   Dependabot cannot read the tag in `defaults/main.yml`, so `.github/docker-pins/Dockerfile`
   carries the same tag for it to update, and CI fails when the two differ. Dependabot is told to
   ignore minor and major bumps, because an odd minor version is a mainline release; moving to the
   next stable line is done by hand.
6. **`no-new-privileges`.** Set unconditionally on the service; nginx does not need to gain
   privileges.
7. **Log rotation by default.** `json-file` with `max-size` and `max-file`, so container logs
   cannot fill the disk.
8. **Docker is a prerequisite.** Preflight fails with a clear message when it is missing.

## Open questions

If a task touches one of these, leave a `# TODO(open-q):` comment:

* **TLS** — whether the role should manage certificate mounts or an ACME flow, or stay a
  pass-through.
* **Hardening** — a read-only root filesystem with `tmpfs` for `/var/cache/nginx` and
  `/run`, and `cap_drop: ALL` with the few capabilities nginx needs, would fit the image's
  requirements but are untested.
* **Replacing `nginx.conf`** — whether a variable for the main config file is worth adding.
* **Image digest pinning** — a variable for a `sha256` digest in addition to the tag.
