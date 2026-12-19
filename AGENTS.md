# Caliper Contributor Guide

Caliper is a live instrument bench for machine learning models. A person and an AI agent build interactive instruments on a running model, during training or inference. The instruments show what the model does and why, and they change it.

This file is the entry point for every contributor, person or AI agent. It gives the read order of the reference and the few rules that no machine checks. The reference pages hold everything else, and this file restates none of it.

## Read Order

Read these pages in this order before a first change:

1. [System Architecture](docs/development/system-architecture.md) gives the properties of a clean codebase, the layers, the command path, the place of new work and the migration state.
2. [Code Conventions](docs/development/code-conventions.md) gives the rules for production code, documentation, commits and pull requests.
3. [Testing](docs/development/testing.md) gives the test suite design, the test rules, the suites and the real-model gate.
4. [Plan](docs/roadmap/plan.md) gives the current trajectory and the order of its entries.
5. [Glossary](docs/reference/glossary.md) gives the one name of each concept.

For work on the interface, also read [UI Principles](docs/development/ui-principles.md).

## Unchecked Rules

No tool checks the rules below, and each contributor keeps them. The reference pages hold every other rule:

- **Same pull request.** A change to behavior or structure changes its reference page in the same pull request.
- **Real-model acceptance.** A feature is accepted on a real model through the path that a person uses, and synthetic fixtures do not replace that run. Each pull request passes the [real-model gate](docs/development/testing.md#local-real-model-gate) before it merges.
- **No time thresholds.** Tests, protocol and interface wait for events, and they never fail on a slow computer. Tests have no sleep and no retry. The only time guard is the job limit of CI.
- **Agent identity.** An AI agent commits under an agent identity with an `@agents.invalid` address, never under the identity of a person.
- **Plan ownership.** Plan entries come only from the user walk in [Product Direction](docs/roadmap/direction.md#user-walk) and the [architecture properties](docs/development/system-architecture.md#architecture-properties). Both change only on the word of the project owner. Agents do not add entries.

## Build and Test Commands

[Setup and Build](docs/development/setup-and-build.md) gives the commands for every build target and for the documentation checks. [Testing](docs/development/testing.md) gives the command for each test suite.
