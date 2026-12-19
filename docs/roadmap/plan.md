# Plan

This page is the one plan of Caliper. It gives the current trajectory with its entries in the order of the work, the later trajectories, and the work outside the plan. Every entry comes from the user walk in [Product Direction](direction.md#user-walk) or from the [architecture properties](../development/system-architecture.md#architecture-properties). Each estimate on this page is an estimate, not a date.

## Plan Rules

These rules give the plan one fixed form:

- **Trajectory.** A trajectory takes one domain to a feature set that works. Only the current trajectory has entries.
- **Source.** An entry exists only if the user walk or the architecture properties have a line for it. Both change only on the word of the project owner, and agents do not add entries.
- **Fields.** Every entry has the same four fields: A Person Can, Source, Done When and Needs First. It also has an estimate, labeled as an estimate, and a status: Done, In progress or Not started.
- **Other work.** Pull requests, tasks and ideas are not plan entries. A pull request or a task links to the entry that it serves, and an idea goes to a GitHub issue.
- **Done.** Done When is a demo that the project owner judges on the real model, or a check that fails visibly when the result is missing.
- **Gate and demo.** Each pull request of an entry passes the [real-model gate](../development/testing.md#local-real-model-gate) of Testing before it merges. Each entry ends with a demo that the project owner judges.

## Current Trajectory

The current trajectory is MNIST Bench on Mac and Linux. It takes the user walk to a feature set that works on the MNIST demo, in Caliper App and Caliper Web, on Mac and Linux. Its end is the Beta. The first five entries come from the architecture properties, and the last six complete the user walk on that structure.

### Order and Estimate

The entries below are in the order of the work. Most entries run one after the other, and these entries run side by side:

- One Command Path starts during Enforced Boundaries, after the split of the main application file.
- Remote Run is a side track beside One Command Path and One Name per Concept.
- Watch runs beside Control from Any Window.

Ordered Layers, Enforced Boundaries, One Command Path and One Name per Concept take 14 weeks in sequence, and about 13 weeks with the overlap (estimate). Thus the trajectory takes about 17 to 18 weeks from the start (estimate).

### One Reference

One reference states the structure, the code rules and the plan, and every other page links to it. [System Architecture](../development/system-architecture.md) and the three standards pages exist. Some older pages still repeat a rule, and each change to such a page removes the copy.

- **A Person Can.** A contributor finds each rule on one reference page and each plan entry on this page.
- **Source.** Architecture property 1.
- **Done When.** The architecture page and the plan page are on `main`, and no second copy of a rule or of the plan exists in the repository.
- **Needs First.** Nothing.
- **Estimate.** 1 week (estimate).
- **Status.** In progress.

### Ordered Layers

The first step, Unused Code Removal, is its own pull request before the move. It deletes files in no build target and targets that nothing builds or tests. It also deletes Python modules that nothing imports and scripts that no workflow, document or script calls. These files go and do not move. The amount of unused code is not known yet.

Then the source tree moves into the eight layer folders of [System Architecture](../development/system-architecture.md#layers), and the interfaces for other code move to `sdk/`. A script moves each file with `git mv` and changes the includes and the CMake source lists. A check runs the script again on the base and compares the result with the pull request. Tests move with their modules, other tests go to the four folders of `tests/` that [Testing](../development/testing.md#test-structure) names, and fixtures go to `support/` under `tests/`. The move rewrites no test, and it completes the cleanup of the top-level layout. Today the layer folders do not exist, and [Module Map](../development/module-map.md) lists the current folders.

- **A Person Can.** A contributor finds each module in the folder of its layer and knows from the folder what the module can use.
- **Source.** Architecture properties 2 and 9.
- **Done When.** The folder list on `main` equals the layer table, and the MNIST demo runs as before on the Mac and on the DGX Spark. The three unused-code checks of [Code Conventions](../development/code-conventions.md#file-size-unused-code-and-repeated-code) run in CI and pass. The removal pull request lists every deleted file with the evidence that nothing used it. No test file sits outside a module tests folder, the test folders of Caliper Py and Caliper JS, or the named `tests/` folders.
- **Needs First.** One Reference.
- **Estimate.** 2 weeks (estimate).
- **Status.** Not started.

### Enforced Boundaries

The tools that [System Architecture](../development/system-architecture.md#layers) names check every include, import and link, and they replace the boundary check scripts of the project. The build fails on a dependency against the layer order. A count on 19 December 2026 found 28 product files and 23 test files with more than 2,000 lines. Parallel work conflicts most often in these files. All of these files split along their current boundaries, and the main application file goes first. Today CMake targets keep the headless builder free of windows and graphics backends, but no tool checks the direction of an include.

Each module gets one test target, and the shared test executable `caliper_tests` goes. A coverage run over the full suite and the real-model acceptance lists the functions that never run. Each of these functions goes, or it gets a named reason to stay.

- **A Person Can.** A contributor sees a change with a wrong include, import or link fail in CI before a review.
- **Source.** Architecture properties 3 and 9.
- **Done When.** A change with a wrong include fails CI, and the boundary checks pass on every test target. A CI check counts lines and fails on a product or test file over 2,000 lines, and the count on `main` is 0. The headless builder builds and passes its tests with no window. The unit suites run under the sanitizers on Linux, and the Mac sanitizer job covers the Mac platform files and the Metal backend.
- **Needs First.** Ordered Layers.
- **Estimate.** 4 weeks (estimate).
- **Status.** Not started.

### One Command Path

Every state change becomes a command in `CommandQueue`, and one thread drains the queue. The actions that the app window still runs outside the queue become commands. These are launch, open, attach, Home, Detach, the Luau run controls and the run bar. Slow commands become jobs that report through one event stream, and Caliper Web reads the same snapshot as Caliper App. Today Caliper API, Caliper MCP, Caliper AI and Caliper Web already submit commands to the queue.

The command table generates the Caliper API reference, the Caliper MCP tools, the Caliper CLI verbs and the bindings of Caliper Py and Caliper JS. It writes optional values in a form that tool clients with single-type schemas accept. Tests submit commands to a headless session with no GPU window and wait for the event that proves the result.

When a behavior gets a command-level test, the same pull request removes its old test that starts the app or drives the scripted interface. Every sleep and numeric time limit leaves the tests, and interface tests exist only in `interface/` under `tests/`. Today the tests have 189 sleep calls, 79 lines with a numeric wait or time limit and 338,000 lines in total. Of the test files, 98 start a process and 21 use the scripted drivers. The suite has no target size, and its size is a result that this entry reports.

- **A Person Can.** A person detaches, pauses or opens an instrument from any client, and every client shows the result.
- **Source.** Architecture properties 4, 6 and 7.
- **Done When.** The project owner detaches, pauses and opens an instrument from the browser window, and the app window follows. The time scan, the retry scan, the interface driver check and the skip check of [Testing](../development/testing.md#design-checks) run in CI and pass. Each test in [issue #549](https://github.com/sternbild-org/caliper-archive/issues/549) has a replacement or a rewrite under the test design. This page reports the new counts against those of today.
- **Needs First.** Enforced Boundaries. The work starts after the split of the main application file and overlaps the rest of Enforced Boundaries.
- **Estimate.** 5 weeks (estimate).
- **Status.** Not started.

### One Name per Concept

Each concept gets one name in the code, the commands, the formats, the docs and the interface. Workspace replaces project, and session means only the state of one open workspace. The terms panel, view, piece, program, entity and primitive overlap, and they become fewer concepts. Blueprint format 5 comes with a reader for format 4. Today `scripts/registry.py` checks product names and retired terms in the listed copies, but older names such as project and widget remain in files and types.

Each MNIST piece keeps one version in the tree, and the demo blueprints pin that version. Blueprint format 5 rewrites the pins in the same step. Test names state behaviors in the words of the [Glossary](../reference/glossary.md). Today jscpd finds 37,600 repeated lines, and about 29,000 of them are in the numbered copies of the MNIST pieces.

- **A Person Can.** A person meets the same word for workspace, instrument and run in Caliper App, Caliper Web, Caliper CLI and the docs.
- **Source.** Architecture properties 5 and 9.
- **Done When.** Workspace, instrument and run have one meaning in the app, the browser, the CLI help and the docs. The scan for retired words passes in CI and covers tests. Each piece folder holds one version. jscpd runs over product code and tests in CI, with its threshold at the measured level.
- **Needs First.** One Command Path.
- **Estimate.** 3 weeks (estimate).
- **Status.** Not started.

### Watch

The MNIST demo has five instruments: Class Separation, Decision Boundary, Digit Occlusion, Spatial Robustness and Stroke Evidence. Class Separation, Stroke Evidence and Spatial Robustness are the acceptance set, and most of this entry exists. Each wait shows its current stage, and a view updates in place and never clears between two updates. Decision Boundary and Digit Occlusion get the same checks at the release. An instrument that fails a check leaves the demo list of that release.

- **A Person Can.** A person watches Class Separation, Stroke Evidence and Spatial Robustness update live during training, with no freeze and no partial draw.
- **Source.** User walk, step 2.
- **Done When.** The project owner watches the three instruments through a full MNIST training run and sees no freeze and no partial draw.
- **Needs First.** One Name per Concept.
- **Estimate.** Half a week (estimate).
- **Status.** Not started.

### Control from Any Window

Today Caliper App opens its instrument in a browser window, and the C++ runtime of the app, compiled to WebAssembly, draws the page with WebGPU. That window is read-only, and a run start from it waits for a card in the app. This entry adds commands, events, approval cards and the side chat to the browser window. The browser keeps its session after a reload. Run control means pause, resume, step, hold and scrub in both windows.

- **A Person Can.** A person pauses, steps, changes a parameter and chats from the browser window or the app window, and each window shows the same state.
- **Source.** User walk, step 4.
- **Done When.** The project owner controls the run from the browser only, and the app follows.
- **Needs First.** One Command Path.
- **Estimate.** 2 weeks (estimate).
- **Status.** Not started.

### Ask and Approve

A person asks the agent in the side chat for a new instrument on the running model, and the agent builds it. Its approval card stays open until a person decides it, in the app or in the browser. The side chat checks an agent edit of a blueprint before the person answers its permission request. An instrument launch from an origin under review waits on its own approval card. When a person accepts a preview, the app compares the edit count and a text digest, and it refuses a changed preview. Today agents build instruments in the side chat and through Caliper MCP, but approval cards close after a wait.

- **A Person Can.** A person asks the agent for a new instrument on the running model. The person approves its card in the app or the browser at any later time and sees the instrument with live data. Nothing expires.
- **Source.** User walk, step 3.
- **Done When.** The project owner asks for an instrument on the real MNIST run and approves it later from the browser. The instrument then shows live data in both windows.
- **Needs First.** Control from Any Window.
- **Estimate.** 1 week (estimate).
- **Status.** Not started.

### Keep and Reuse

Most of this entry exists. A person saves and edits an instrument, opens a built-in instrument as a saved copy, and keeps the undo history across restarts ([Saved Instruments](../builder/saved-instruments.md)). This entry checks the same path for an instrument that the agent built.

- **A Person Can.** A person saves the instrument that the agent built, closes Caliper, and opens the instrument on a new run.
- **Source.** User walk, step 5.
- **Done When.** The project owner opens the saved agent instrument on a new MNIST run and sees live data.
- **Needs First.** Ask and Approve.
- **Estimate.** Half a week (estimate).
- **Status.** Not started.

### Remote Run

Today a training script on a Linux machine with CUDA streams to a Mac over an SSH tunnel. Caliper App and Caliper Web show the live run ([Network Streaming](../python/network-streaming.md)). This entry adds session containers. A session container runs one headless Caliper session on Linux, draws offscreen with Vulkan, and needs no display. Each container has its own memory limit, data volume, port and token, and a memory measurement sets how many sessions one DGX Spark holds. A review of the stream security comes before the first session container.

- **A Person Can.** A person takes the whole walk while the model trains on a DGX Spark. The person uses the app over an SSH tunnel or a browser against a session container.
- **Source.** User walk, step 6.
- **Done When.** Two session containers run at once, one with MNIST and one with Gemma 2 2B, and a stop of one does not disturb the other.
- **Needs First.** Enforced Boundaries. The final check also needs Control from Any Window.
- **Estimate.** 2 weeks (estimate).
- **Status.** Not started.

### Open a Running Model

Today a one-command install places Caliper App on Apple Silicon macOS, and a Linux machine with CUDA runs the producer of a session ([Installation](../introduction/installation.md)). This entry makes one release for Mac and Linux. Caliper builds, tests and ships on Linux on arm64, with a Caliper Py wheel. A local live session on Linux arm64 uses POSIX shared memory.

- **A Person Can.** A person installs Caliper on a clean Mac or a clean Linux machine with one command, opens the MNIST demo, and attaches a PyTorch script.
- **Source.** User walk, step 1.
- **Done When.** The Beta release installs on a clean account on a Mac and on a Linux machine, and it reaches live instruments with no source build.
- **Needs First.** All other entries.
- **Estimate.** 1 week (estimate).
- **Status.** Not started.

## Later Trajectories

A later trajectory gets entries when the trajectory before it ends. The later trajectories follow in this order:

1. **Language Model Bench.** The same walk runs on language models from Hugging Face model folders.
2. **Hosted Sessions.** Sign-in and a relay let a person outside the local network use a session.
3. **Run History.** A person records a run, scrubs through it, and restarts it from a checkpoint.

## Outside the Plan

This work has no entry and no trajectory:

- Windows work beyond the current core build in CI.
- Sharing and marketplace features.
- Any idea with no line in the user walk. Such an idea is a GitHub issue.
