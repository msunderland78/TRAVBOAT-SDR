# Deployment

Reserved for SDR-specific Dockerfiles, Compose definitions and deployment notes
after runtime selection. BOATPI5 is ARM64; verify package/image support and pin
tested versions/digests. No runnable Compose file exists at this checkpoint.

Required public-facing application port is HTTPS **9443** on an agreed binding.
Coordinate shared NGINX, host permissions and boot integration in the parent
repository. Record USB identity, privilege scope, storage, authentication,
certificates, health and rollback before deployment. Do not mount GLOBAL.env.
