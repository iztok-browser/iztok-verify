<!-- zr-scaffolding: v1 -->
# src/: hexagonal layout

All first-party source code lives here, arranged as ports and adapters ([ZR-STD-001](https://github.com/zr-standards/repo-scaffolding/blob/main/STANDARD.md)).

| Directory | Holds | May depend on |
|---|---|---|
| `domain/` | entities, value objects, domain services, domain events | nothing outside the standard library |
| `application/` | use cases that orchestrate the domain | `domain/`, `ports/` |
| `ports/inbound/` | use-case interfaces the outside world calls | `domain/` |
| `ports/outbound/` | interfaces the application needs (repositories, gateways, publishers, clock) | `domain/` |
| `adapters/inbound/` | HTTP, CLI, gRPC, consumers, schedulers: they call inbound ports | `ports/inbound/` |
| `adapters/outbound/` | databases, HTTP clients, queues, files: they implement outbound ports | `ports/outbound/` |
| `bootstrap/` | composition root: configuration, wiring, entry points | everything |

Dependencies point inwards only. An adapter never imports another adapter.

Code that predates this scaffolding stays where it is until it is migrated, one bounded context per pull request.
Where a toolchain fixes the layout (Cargo, Maven, Go `internal/`), see the language mapping in the standard.
