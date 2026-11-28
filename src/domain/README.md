# domain

Entities, value objects, domain services and domain events. Pure business rules: no framework, no I/O, no clock or randomness (inject those through outbound ports).

Naming: entities and value objects are singular nouns (`Robot`, `CrawlUrl`); events are noun + past tense (`RobotDispatched`).

See [ZR-STD-001](https://github.com/zr-standards/repo-scaffolding/blob/main/STANDARD.md).
