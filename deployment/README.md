# Deployment

Reserved for SDR-specific Dockerfiles, Compose definitions and deployment notes
after runtime selection. BOATPI5 is ARM64; verify package/image support and pin
tested versions/digests. No runnable Compose file exists at this checkpoint.

Required browser-facing application port is HTTPS **9443** on an agreed private binding.
Coordinate shared NGINX, host permissions and boot integration in the parent
repository. Record USB identity, privilege scope, storage, authentication,
certificates, health and rollback before deployment. Do not mount GLOBAL.env.

See the [implementation plan](../docs/implementation-plan.md) and proposed
[ADR 0002](../docs/decisions/0002-container-website-architecture.md): gateway/API
first, hardware and jobs optional. The owner requests a self-signed server
certificate with browser bypass initially, through at least December 2028, and
their existing internal CA later. Host bindings/certificates/USB startup belong
to the parent deployment override; preserve navigation's current NGINX instance.
