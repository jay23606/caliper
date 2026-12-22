"""Move producer checks, cursor operations and graph edits into their own files.

Run once from the repository root before the split. Section markers name whole
definitions. Refuse an occupied output to avoid replacement of unrelated work.
"""

from pathlib import Path


def create(file, text):
    with file.open("x", encoding="utf-8") as out:
        out.write(text)


def insert(file, marker, added):
    text = file.read_text()
    if text.count(marker) != 1:
        raise ValueError(f"Expected one {marker!r} in {file}")
    file.write_text(text.replace(marker, marker + added))


def producer():
    folder = Path("src/compute/producer")
    source = folder / "producer_runtime.inc"
    text = source.read_text()
    checks = text.index("bool is_array_name(")
    compiler = text.index("#if defined(CALIPER_PRODUCER_HAVE_WGSL)\nusing ModuleOwner", checks)
    layout = text.index("// ---- the derive half", compiler)
    shapes = text.index("// The uniform `shapes`:", layout)
    piece = text.index("#if defined(CALIPER_PRODUCER_HAVE_SANDBOX)\n// The piece", shapes)
    end = text.index("}  // namespace\n\nextern", piece)
    output = folder / "producer_declarations.inc"
    create(output, """\
// Program and derive declarations share the producer's format limits.
// The caller owns the descriptors and imports. These checks return errors
// before device allocation and keep no mutable state between calls.

""" + text[checks:compiler] + text[layout:shapes] + text[piece:end].rstrip() + "\n")
    source.write_text(text[:checks] + '#include "compute/producer/producer_declarations.inc"\n\n'
                      + text[compiler:layout] + text[shapes:piece] + text[end:])
    registry = Path("registry/codes.toml")
    registry.write_text("".join(
        line.replace(str(source), str(output))
        if "kCommandNotImplemented" in line or "kPieceHashMismatch" in line else line
        for line in registry.read_text().splitlines(keepends=True)
    ))


def cursor():
    folder = Path("src/core/session")
    source = folder / "history.cpp"
    text = source.read_text()
    start = text.index("std::int64_t nearest_kept_step(")
    copy = text.index("std::unique_ptr<StepHistorySource> StepHistory::copy()", start)
    export = text.index("nlohmann::json cursor_json(", copy)
    end = text.index("}  // namespace caliper_builder", export)
    create(folder / "cursor.cpp", """\
// The session and browser mirror use the same cursor over sorted steps.
// The caller owns the cursor and serializes access. Out-of-range requests
// use the nearest available step.
#include "core/session/history.h"

#include <algorithm>
#include <cmath>

namespace caliper_builder {

""" + text[start:copy] + text[export:])
    source.write_text(text[:start] + text[copy:export] + text[end:])
    insert(folder / "CMakeLists.txt", "    history.cpp\n", "    cursor.cpp\n")
    insert(Path("web/wasm/CMakeLists.txt"), "    ${_builder}/session/history.cpp\n",
           "    ${_builder}/session/cursor.cpp\n")


def graph():
    folder = Path("src/app/builder")
    source = folder / "builder_pane_draw.cpp"
    text = source.read_text()
    start = text.index("bool BuilderPane::run_graph_plan(")
    end = text.index("// ---- Sources", start)
    commands = text[start:end]
    run = commands.index("        std::string state = port_->live_snapshot(")
    pause = commands.index('        inv.name = "run.pause";', run)
    snapshot = commands[run:pause].replace("        ", "    ")
    commands = commands[:run] + "        const std::string state = graph_run_state();\n" + commands[pause:]
    commands = commands.replace("draw_->graph.", "graph->")
    commands = commands.replace("if (ok && !plan.select_node.empty() && draw_)",
                                "if (auto* graph = graph_state(); ok && !plan.select_node.empty() && graph)")
    commands = commands.replace("if (ok && draw_)", "if (auto* graph = graph_state(); ok && graph)")
    commands = commands.replace("if (blocked() || !draw_) return false;",
                                "if (blocked()) return false;\n    auto* selection = graph_state();\n"
                                "    if (!selection) return false;")
    commands = commands.replace(" : graph->selected_link_keys", " : selection->selected_link_keys")
    commands = commands.replace(" = graph->selected_node_keys;", " = selection->selected_node_keys;")
    create(folder / "builder_graph.cpp", """\
// The builder pane applies node edits and live commands on the frame thread.
// The pane owns the selection and reports command refusals to the caller.
#include "app/builder/builder_pane.h"
#include "app/builder/node_editor_draw.h"
#include "app/builder/node_editor_edit.h"
#include "protocol/caliper_codes.gen.h"

#include <utility>

namespace caliper_host {

namespace cb = caliper_builder;
namespace blueprint = caliper_builder::blueprint;

""" + commands + "}  // namespace caliper_host\n")
    source.write_text(text[:start] + """\
NodeEditorState* BuilderPane::graph_state() {
    return draw_ ? &draw_->graph : nullptr;
}

std::string BuilderPane::graph_run_state() const {
""" + snapshot + """\
    return state;
}

""" + text[end:])
    header = folder / "builder_pane.h"
    insert(header, "struct NodeEditPlan;\n", "struct NodeEditorState;\n")
    insert(header, "    void draw_graph(const BlueprintRect& rect);\n",
           "    NodeEditorState* graph_state();\n    std::string graph_run_state() const;\n")
    insert(folder / "builder_pane.cmake", "    ${_pane_dir}/builder_pane_draw.cpp\n",
           "    ${_pane_dir}/builder_graph.cpp\n")


if __name__ == "__main__":
    producer()
    cursor()
    graph()
