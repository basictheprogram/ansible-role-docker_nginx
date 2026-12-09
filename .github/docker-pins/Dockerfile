# Not built, and not used by the role. Dependabot reads this file to find newer
# patch releases of the nginx image, because it cannot read the tag in
# defaults/main.yml. The tag below must equal docker_nginx_version in
# defaults/main.yml: CI fails a pull request where they differ, so update the
# default in the same pull request that bumps this file.
FROM nginx:1.30.9
