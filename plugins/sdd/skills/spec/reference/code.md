# Code quality

The project's conventions, linters and architecture come first, found in the order [workspace.md](workspace.md)
gives. Where the project says nothing, the code and other files a task writes follow these rules.

- **No magic values.** A literal that carries meaning (a limit, timeout, status, key, path, or a message matched
  elsewhere) is a named constant or configuration value, defined once by the module that owns it. Reuse the one that
  already exists.
- **Separate concerns.** Each unit has one responsibility; business rules stay apart from I/O, frameworks and
  presentation. Follow the project's existing architecture; where it separates a core from its infrastructure (Clean,
  hexagonal or layered architecture), dependencies point toward the core and the core imports no framework.
- **Reuse before writing.** Search for an existing helper, type or pattern before adding one. Extract shared code when
  two copies would have to change together, not for a one-time operation.
- **Build for the spec.** Extension points, configurability and scaling only where a requirement or invariant asks
  for them, never for hypothetical future needs.
- **No defensive noise.** No assertions, error handling, fallbacks or defaults for cases that cannot happen; validate
  at system boundaries (user input, external services). Comments say why, only where the code cannot.
- **Fix the root cause.** Never hide a failure behind a fallback, a broader catch, a retry, a weakened test or code
  written to pass one specific test.
- **Clear over clever.** Names say what a thing is or does; early returns or a named helper replace deep nesting. A
  shorter version that is harder to read is not simpler: keep the clearer one.
- **Refactor without changing behavior.** Same outputs, errors, side effects and order as before, with the existing
  tests passing unedited.
- **Leave touched code better.** Bring the code a task already edits up to these rules when the change is small and
  tests cover it. A larger cleanup within those files is its own behavior-preserving commit before the task; anything
  beyond them goes under Deferred.
