# Ansible Role: docker_nginx

Deploys the official [nginx](https://hub.docker.com/_/nginx) Docker image as a Docker Compose
service on a single host. It creates the Docker networks nginx joins, renders the `conf.d`
configuration and the compose file, brings the project up, tests and reloads the configuration
when it changes, and waits for a health URL.

It does not install Docker.

## Requirements

* Ansible core >= 2.20
* The `community.docker` collection, declared in `requirements.yml`. Install it with
  `ansible-galaxy collection install -r requirements.yml`.
* Docker Engine and the Compose v2 plugin on the host.

## Supported Platforms

Debian (trixie) and Ubuntu (noble, resolute).

## Role Variables

All variables are in `defaults/main.yml` and documented in `meta/argument_specs.yml`.

| Variable | Default | Description |
| :--- | :--- | :--- |
| `docker_nginx_image` / `docker_nginx_version` | `nginx` / `1.30.9` | Image and tag. The default is an exact tag from the stable release line. The role pulls only a missing image, so a host keeps its image until the tag changes. |
| `docker_nginx_container_name` | `nginx` | Container name. |
| `docker_nginx_project_name` | `nginx` | Compose project name. |
| `docker_nginx_compose_dir` | `/opt/nginx` | Holds `compose.yml` and `conf.d/`. |
| `docker_nginx_networks` | `[]` | Docker networks the container joins. The role creates each one that is missing. |
| `docker_nginx_ports` | `["80:80"]` | Compose port mappings. `[]` publishes nothing. |
| `docker_nginx_conf_d` | a default server | `{file name ending in .conf: content}` rendered into `conf.d/`. |
| `docker_nginx_volumes` | `[]` | Extra bind mounts or named volumes, in compose short syntax. |
| `docker_nginx_env` | `{}` | Container environment, visible in `compose.yml`. |
| `docker_nginx_labels` | `{}` | Extra container labels. |
| `docker_nginx_log_driver` / `docker_nginx_log_options` | `json-file` / rotate at 10m, 3 files | Docker logging for the container. |
| `docker_nginx_verify_ready` / `docker_nginx_verify_url` / `docker_nginx_verify_timeout` | `true` / `http://127.0.0.1/healthz` / `60` | Wait for the URL to answer 200 after the container starts. |

### Configuration

`docker_nginx_conf_d` is a mapping of file name to content. The files are mounted read-only at
`/etc/nginx/conf.d`. Setting the variable replaces the default, which serves a static page and a
`/healthz` endpoint, and a `.conf` file on the host that is not listed is removed. When a file
changes the role runs `nginx -t` in the container and, if it passes, `nginx -s reload`, so a bad
configuration leaves the running one in place.

```yaml
docker_nginx_conf_d:
  default.conf: |
    server {
        listen 80 default_server;
        location = /healthz { return 200 "ok\n"; }
        location / { proxy_pass http://app:8080; }
    }
docker_nginx_networks:
  - web
```

### Ports and firewalls

Ports published by Docker bypass host firewalls such as ufw. Bind to an address
(`"127.0.0.1:8080:80"`) or restrict access upstream. For TLS, add `"443:443"` to `docker_nginx_ports`,
mount the certificates with `docker_nginx_volumes` and reference them in `docker_nginx_conf_d`.

## Task Flow

1. **Preflight** (always runs): checks the ansible-core version and OS family, the project name,
   image and tag, the shape of the list and mapping variables, each port mapping, each `conf.d`
   file name, the verification URL, and that Docker is installed.
2. **Network**: creates each Docker network in `docker_nginx_networks` that is missing.
3. **Install**: creates the compose and `conf.d` directories, writes the `conf.d` files, removes
   unlisted `.conf` files, and renders `compose.yml`.
4. **Service**: runs `docker compose up` for the project.
5. **Verify**: waits for `docker_nginx_verify_url` to answer 200.

## Example Playbook

```yaml
- name: Deploy nginx
  hosts: web
  become: true
  roles:
    - role: realtime.docker_nginx
      vars:
        docker_nginx_version: "1.28-alpine"
        docker_nginx_ports:
          - "80:80"
```

## License

MIT

## Author Information

Bob Tanner, Real Time Enterprises, Inc.
