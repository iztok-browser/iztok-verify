# adapters/outbound

Driven adapters: database repositories, HTTP/API clients, queue publishers, file and cloud storage. Each implements one outbound port and has a contract test against it.

Naming: directory `<technology>-<port>` (`postgres-robot-repository`), type `<Technology><Port>` (`PostgresRobotRepository`); fakes `InMemory<Port>`.

See [ZR-STD-001](https://github.com/zr-standards/repo-scaffolding/blob/main/STANDARD.md).
