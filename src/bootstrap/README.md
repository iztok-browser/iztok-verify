# bootstrap

Composition root: reads configuration, constructs adapters, injects them into use cases and starts the inbound adapters. The only place that names concrete adapters.

Naming: entry points `main`, configuration keys `ZR_<SERVICE>_<SETTING>`.

See [ZR-STD-001](https://github.com/zr-standards/repo-scaffolding/blob/main/STANDARD.md).
