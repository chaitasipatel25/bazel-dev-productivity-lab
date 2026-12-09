# Bazel Developer Productivity Lab

A hands-on Python monorepo demonstrating Bazel-based
build orchestration and developer productivity.

## Repository layout

- libs/common: Shared Python functionality
- services/orders: Order service
- services/inventory: Inventory service

## Build services

bazel build //services/orders:orders
bazel build //services/inventory:inventory

## Run services

bazel run //services/orders:orders
bazel run //services/inventory:inventory

## Run tests

bazel test //...

## Inspect dependencies

bazel query 'deps(//services/orders:orders)'

## Inspect all targets

bazel query //...

## Technology

- Bazel
- Bazelisk
- rules_python
- Python 3.11
- Bzlmod
