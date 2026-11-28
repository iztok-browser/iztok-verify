# adapters/inbound

Driving adapters: HTTP/gRPC handlers, CLI commands, message consumers and schedulers. They translate external input and call inbound ports. They never contain business rules.

Naming: directory `<technology>-<subject>` (`http-robots`), type `<Technology><Subject><Kind>` (`HttpRobotsController`).

See [ZR-STD-001](https://github.com/zr-standards/repo-scaffolding/blob/main/STANDARD.md).
