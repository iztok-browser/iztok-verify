# tests

- `unit/`: domain and application, with in-memory fakes of the outbound ports.
- `integration/`: adapters against real dependencies (containers, test instances).
- `contract/`: each outbound adapter against the behaviour its port promises.

See [ZR-STD-001](https://github.com/zr-standards/repo-scaffolding/blob/main/STANDARD.md).
