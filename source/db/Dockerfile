FROM postgres:16-alpine

# Only reachable from containers on net-vpc-app (i.e. app-server).
# Not attached to net-vpc-web, net-hybrid-link, or net-private-dc at all -
# this is Database Isolation enforced structurally, not just by firewall rule.

COPY init.sql /docker-entrypoint-initdb.d/init.sql

EXPOSE 5432
