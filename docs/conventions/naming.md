<!-- Copied from ZR-STD-001 section 3; the standard is authoritative: https://github.com/zr-standards/repo-scaffolding/blob/main/STANDARD.md -->
# Naming conventions

## Repositories and directories
- Repository names: lowercase kebab-case, `<domain>[-<qualifier>]`, e.g. `robots-dispatcher`, `site-action-manifest`.
  Do not repeat the organization name. Infrastructure repos are named after the system they deploy (`keycloak`, `zot`).
- Directories: lowercase kebab-case, except where a toolchain requires otherwise (Go packages: lowercase single word;
  Java packages: lowercase dotted; Python packages: snake_case).

## Files
- Documentation, scripts, manifests: kebab-case (`release-process.md`, `sync-mirrors.sh`, `deploy-values.yaml`).
- Source files: the language idiom: Rust/Python `snake_case.rs|py`, Go `snake_case.go`, Java/Kotlin `PascalCase.java`,
  TypeScript `kebab-case.ts`, XSLT/XProc `kebab-case.xsl|xpl`.
- Well-known files keep their canonical names: `README.md`, `LICENSE`, `CHANGELOG.md`, `CONTRIBUTING.md`,
  `CODEOWNERS`, `Containerfile`, `justfile`.
- ADRs: `docs/adr/NNNN-kebab-title.md`, numbered from 0001.

## Hexagonal elements
| Element | Pattern | Example |
|---|---|---|
| Entity / value object | singular noun | `Robot`, `CrawlUrl`, `Delegation` |
| Domain event | noun + past-tense verb | `RobotDispatched`, `DelegationRevoked` |
| Inbound port (use case) | verb + noun (+ `UseCase` where the language needs a suffix) | `DispatchRobot`, `RevokeDelegationUseCase` |
| Use-case implementation | `<UseCase>Service` or `<UseCase>Handler` | `DispatchRobotService` |
| Outbound port | capability noun: `<Noun>Repository`, `<Noun>Gateway`, `<Noun>Publisher`, `Clock`, `IdGenerator` | `RobotRepository`, `IdentityGateway` |
| Inbound adapter | `<technology>-<subject>` dir / `<Technology><Subject><Kind>` type | `http-robots/HttpRobotsController`, `cli/RobotsCommand` |
| Outbound adapter | `<technology>-<port>` dir / `<Technology><Port>` type | `postgres-robot-repository/PostgresRobotRepository` |
| Test fake | `InMemory<Port>` / `Fake<Port>` | `InMemoryRobotRepository` |

## Code identifiers (unless the language idiom overrides)
- Types: PascalCase. Functions and variables: the language idiom (camelCase in Java/TS/Go, snake_case in Rust/Python).
- Constants: SCREAMING_SNAKE_CASE (Go: MixedCaps).
- Booleans read as predicates: `isActive`, `has_token`, `canRetry`.

## Runtime and delivery
- Environment variables: `ZR_<SERVICE>_<SETTING>` in SCREAMING_SNAKE_CASE, e.g. `ZR_ROBOTS_DISPATCHER_LISTEN_ADDR`.
- Container images: `<registry>/<org>/<repo>[-<component>]:<semver>`; Kubernetes resources, Helm releases, DNS labels:
  lowercase kebab-case, `<repo>[-<component>]`.
- Branches: `<type>/<kebab-summary>` with type one of `feat`, `fix`, `chore`, `docs`, `refactor`, `test`, `ci`.
- Commits: Conventional Commits (`feat(dispatcher): add retry budget`).
- Tags and releases: SemVer with a `v` prefix (`v1.4.0`).

