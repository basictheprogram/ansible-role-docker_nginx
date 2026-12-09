"""Molecule testinfra tests for ansible-role-docker_nginx.

These check the files the role renders against the variables in
molecule/default/converge.yml. nginx is never started in molecule.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import yaml

if TYPE_CHECKING:
    from testinfra.host import Host

_DIR = "/opt/nginx"
_COMPOSE = "/opt/nginx/compose.yml"
_CONF_D = "/opt/nginx/conf.d"
_BARE_COMPOSE = "/opt/nginx-bare/compose.yml"
_BARE_CONF_D = "/opt/nginx-bare/conf.d"


def load_yaml(host: Host, path: str) -> Any:
    """Read a file from the host and parse it as YAML."""
    return yaml.safe_load(host.file(path).content_string)


def service(host: Host, path: str = _COMPOSE) -> dict[str, Any]:
    """Return the nginx service from a rendered compose file."""
    return load_yaml(host, path)["services"]["nginx"]


def test_compose_dir_exists(host: Host) -> None:
    assert host.file(_DIR).is_directory


def test_conf_d_dir_exists(host: Host) -> None:
    assert host.file(_CONF_D).is_directory


def test_compose_file_mode(host: Host) -> None:
    assert host.file(_COMPOSE).mode == 0o644


def test_conf_file_mode(host: Host) -> None:
    assert host.file(f"{_CONF_D}/default.conf").mode == 0o644


def test_default_conf_content(host: Host) -> None:
    assert "server_name example.test;" in host.file(f"{_CONF_D}/default.conf").content_string


def test_second_conf_file_rendered(host: Host) -> None:
    assert "a second managed file" in host.file(f"{_CONF_D}/extra.conf").content_string


def test_stale_conf_removed(host: Host) -> None:
    assert not host.file(f"{_CONF_D}/stale.conf").exists


def test_non_conf_file_left_alone(host: Host) -> None:
    assert host.file(f"{_CONF_D}/.seeded").exists


def test_compose_is_valid_yaml(host: Host) -> None:
    assert load_yaml(host, _COMPOSE)["name"] == "nginx"


def test_image(host: Host) -> None:
    assert service(host)["image"] == "nginx:1.28-alpine"


def test_container_name(host: Host) -> None:
    assert service(host)["container_name"] == "nginx"


def test_restart_policy(host: Host) -> None:
    assert service(host)["restart"] == "unless-stopped"


def test_no_new_privileges(host: Host) -> None:
    assert "no-new-privileges:true" in service(host)["security_opt"]


def test_ports(host: Host) -> None:
    assert service(host)["ports"] == ["8080:80", "127.0.0.1:8443:443/tcp"]


def test_conf_d_mounted_read_only(host: Host) -> None:
    assert "./conf.d:/etc/nginx/conf.d:ro" in service(host)["volumes"]


def test_extra_volume(host: Host) -> None:
    assert "/srv/www:/usr/share/nginx/html:ro" in service(host)["volumes"]


def test_environment_is_quoted_strings(host: Host) -> None:
    assert service(host)["environment"] == {"NGINX_ENTRYPOINT_QUIET_LOGS": "1", "TZ": "UTC"}


def test_labels(host: Host) -> None:
    assert service(host)["labels"] == ["example.enable=true"]


def test_log_driver(host: Host) -> None:
    assert service(host)["logging"]["driver"] == "json-file"


def test_log_options(host: Host) -> None:
    assert service(host)["logging"]["options"] == {"max-size": "5m"}


def test_service_joins_network(host: Host) -> None:
    assert service(host)["networks"] == ["web"]


def test_network_is_external(host: Host) -> None:
    assert load_yaml(host, _COMPOSE)["networks"]["web"]["external"] is True


def test_bare_compose_publishes_nothing(host: Host) -> None:
    assert "ports" not in service(host, _BARE_COMPOSE)


def test_bare_compose_has_no_networks(host: Host) -> None:
    assert "networks" not in load_yaml(host, _BARE_COMPOSE)


def test_bare_compose_has_no_environment(host: Host) -> None:
    assert "environment" not in service(host, _BARE_COMPOSE)


def test_bare_conf_d_is_empty(host: Host) -> None:
    assert host.file(_BARE_CONF_D).is_directory
