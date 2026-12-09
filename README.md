# Bazel Developer Productivity Lab

A hands-on Python monorepo demonstrating how **Bazel can improve developer productivity through dependency-aware builds, targeted test execution, incremental caching, and build observability**.

This project explores practical build-system concepts used in large software repositories: modeling dependencies, identifying impacted tests, avoiding unnecessary work, and measuring CI build behavior.

## Engineering Goals

The lab demonstrates how to:

- Model a multi-service monorepo using Bazel targets and explicit dependencies.
- Share common functionality across independently buildable services.
- Identify impacted test targets using Bazel's dependency graph.
- Select tests based on changed source files instead of always running the entire suite locally.
- Leverage incremental builds and test-result caching.
- Capture and analyze build metrics using the Bazel Build Event Protocol (BEP).
- Integrate Bazel into GitHub Actions CI.

## Architecture

The repository contains two independently buildable Python services and a shared library.

```mermaid
graph TD
    A[Orders Service] --> B[Common Library]
    C[Inventory Service] --> B
    D[Orders Tests] --> A
    E[Inventory Tests] --> C
    F[Common Tests] --> B

    G[Git Change Analyzer] --> H[Bazel Query]
    H --> I[Affected Test Targets]

    J[GitHub Actions] --> K[Bazel Test //...]
    K --> L[Build Event Protocol]
    L --> M[BEP Metrics Analyzer]
    M --> N[Build Metrics JSON]
```

### Repository Structure

```text
bazel-dev-productivity-lab/
├── .github/
│   └── workflows/
│       └── bazel-ci.yml
├── libs/
│   └── common/
│       ├── common/
│       │   ├── __init__.py
│       │   └── catalog.py
│       ├── tests/
│       │   └── catalog_test.py
│       └── BUILD.bazel
├── services/
│   ├── orders/
│   │   ├── service.py
│   │   ├── tests/
│   │   │   └── service_test.py
│   │   └── BUILD.bazel
│   └── inventory/
│       ├── service.py
│       ├── tests/
│       │   └── service_test.py
│       └── BUILD.bazel
├── tools/
│   ├── affected_targets.py
│   └── summarize_bep.py
├── .bazelrc
├── .bazelversion
├── MODULE.bazel
└── README.md
```

## Bazel Dependency Model

Each service is modeled as a Bazel Python library and executable, with explicit dependencies on the shared library.

The dependency graph allows Bazel to understand which targets are affected by a source change.

For example:

```bash
# Inspect the orders service dependency graph
bazel query 'deps(//services/orders:orders)'

# Find all reverse dependencies of the shared library
bazel query 'rdeps(//..., //libs/common:common)'

# Find tests affected by the orders service library
bazel query 'kind(".*_test rule", rdeps(//..., //services/orders:orders_lib))'
```

A change to the shared library can impact both services and their tests, while a change isolated to the orders service should not require running inventory tests.

## Dependency-Aware Test Selection

The project includes a Git-aware test selection utility:

```text
tools/affected_targets.py
```

It identifies changed files, maps source files to Bazel targets, and uses Bazel reverse-dependency queries to determine affected test targets.

### Example 1: Orders Service Change

When a source file under `services/orders` changes:

```bash
python tools/affected_targets.py
```

Expected selection:

```text
Affected test targets:
  //services/orders:orders_test
```

Only the orders test target is selected.

To execute the selected tests:

```bash
python tools/affected_targets.py --run
```

### Example 2: Shared Library Change

When the shared catalog library changes:

```text
Affected test targets:
  //libs/common:common_test
  //services/inventory:inventory_test
  //services/orders:orders_test
```

The analyzer recognizes that both services depend on the shared library and selects their tests accordingly.

### Safety and Fallback Behavior

The analyzer favors correctness over aggressive test reduction.

It falls back to the full test suite when changes involve Bazel configuration, build definitions, or files it cannot safely map to test targets. Deleted files also trigger a full-suite fallback.

Documentation-only changes do not require test execution.

The default mode reports selected tests without running them. Use `--run` to execute the selection.

## Incremental Builds and Caching

Bazel tracks declared dependencies and reuses previously computed build and test results when their inputs have not changed.

Explore this behavior with:

```bash
# Initial build
bazel build //...

# Repeat the build to observe cache reuse
bazel build //...

# Run the complete test suite
bazel test //...

# Repeat to observe test-result caching
bazel test //...
```

The project demonstrates two important concepts:

- **Incremental builds:** Unchanged build actions can be reused.
- **Test-result caching:** Tests whose inputs have not changed can reuse previous successful results.

Bazel can analyze all requested test targets while avoiding the actual execution of tests whose cached results remain valid. This is distinct from Git-based affected-test selection.

## CI/CD and Build Observability

GitHub Actions runs the Bazel build and test workflow on pushes and pull requests targeting `main`.

Workflow:

```text
GitHub Push / Pull Request
          |
          v
     GitHub Actions
          |
          v
     Bazel Test //...
          |
          v
  Build Event Protocol
          |
          v
   BEP Metrics Analyzer
          |
          v
    Build Metrics JSON
          |
          v
  Upload CI Artifacts
```

### Build Event Protocol

Bazel generates a Build Event Protocol (BEP) JSON event stream containing build lifecycle and execution information.

The project includes:

```text
tools/summarize_bep.py
```

The parser extracts metrics including:

- Build success status
- Number of executed actions
- Action cache hits and misses
- Total wall-clock time
- Analysis and execution phase duration
- Test result attempts and statuses

Generate a local metrics report:

```bash
bazel test //... --build_event_json_file=bep.json

python tools/summarize_bep.py bep.json
```

The script produces:

```text
bazel-metrics.json
```

### Sample CI Metrics

The first successful GitHub Actions run produced the following results:

| Metric | Result |
|---|---:|
| Build status | Successful |
| BEP events processed | 93 |
| Actions executed | 39 |
| Cache hits | 0 |
| Cache misses | 44 |
| Wall time | 9,694 ms |
| Analysis phase | 3,370 ms |
| Execution phase | 2,391 ms |
| Test targets passed | 3 / 3 |

These are measurements from the initial CI run, not a performance comparison or benchmark. The initial run started without a previously populated Bazel cache; subsequent runs can demonstrate cache reuse.

### CI Artifacts

Each workflow run uploads:

- `bep.json` — raw Bazel build event stream.
- `bazel-metrics.json` — summarized build metrics.

The artifacts can be downloaded from the GitHub Actions run.

[View GitHub Actions CI run](https://github.com/chaitasipatel25/bazel-dev-productivity-lab/actions/runs/48391546634)

## Running the Project Locally

### Prerequisites

- macOS or Linux
- Git
- Bazelisk
- Python 3.11 toolchain configured through Bazel

Install Bazelisk on macOS:

```bash
brew install bazelisk
```

Clone the repository:

```bash
git clone https://github.com/chaitasipatel25/bazel-dev-productivity-lab.git

cd bazel-dev-productivity-lab
```

### Build

```bash
bazel build //...
```

### Run Services

```bash
bazel run //services/orders:orders

bazel run //services/inventory:inventory
```

### Run Tests

```bash
bazel test //...
```

### Inspect Targets

```bash
bazel query //...
```

### Generate Build Metrics

```bash
bazel test //... --build_event_json_file=bep.json

python tools/summarize_bep.py bep.json
```

## Technology Stack

- **Build system:** Bazel 8.4.2
- **Bazel version management:** Bazelisk
- **Dependency management:** Bzlmod
- **Build rules:** rules_python
- **Language:** Python 3.11
- **Testing:** Python unittest
- **CI/CD:** GitHub Actions
- **Build observability:** Bazel Build Event Protocol (BEP)
- **Automation:** Python, Git

## Key Takeaways

This project explores the intersection of build systems and developer productivity:

1. Explicit dependency modeling enables more precise build and test impact analysis.
2. Reverse dependency queries can identify which tests are affected by a source change.
3. Incremental execution and caching reduce unnecessary repeated work.
4. Git-aware test selection provides a practical layer on top of Bazel's dependency graph.
5. BEP makes build execution measurable and provides data for CI observability.

The broader goal is to understand how build infrastructure can help engineering teams get faster feedback, reduce unnecessary CI work, and improve the development experience in large monorepositories.
