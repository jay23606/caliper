"""Group live attachment, settings, scripted input and frame data with their owners."""

from pathlib import Path

app = Path("src/app/application")


def between(text, start, end):
    first = text.index(start)
    return text[first:text.index(end, first)]


def move(name, start, end, dest, marker):
    source = app / name
    text = source.read_text()
    part = between(text, start, end)
    target = app / dest
    other = target.read_text()
    pos = other.index(marker)
    target.write_text(other[:pos] + part + other[pos:])
    source.write_text(text.replace(part, "", 1))


def drivers():
    frame = app / "frame_loop.cpp"
    text = frame.read_text()
    start = text.index("// The UI drivers' presses")
    startup = app / "application.cpp"
    init = startup.read_text()
    script = between(init, "    // Testing aid: CALIPER_TEST_UI=", "    // CALIPER_FRAME_LOG=")
    with (app / "ui_drivers.cpp").open("x") as output:
        output.write("""\
// The frame thread supplies scripted input to the hidden app. CaliperApp
// owns both drivers and reports script errors on the standard error stream.
#include "app/application/application.h"
#include "app/builder/blueprint_ui_driver.h"
#include "app/shell/stderr_line.h"
#include "protocol/env_gen.h"
#include "runtime/live/live_ui_driver.h"
#include <GLFW/glfw3.h>
#include <backends/imgui_impl_glfw.h>
#include <cstdlib>
#include <memory>
#include <string>
#include <utility>
#include <vector>
#if CALIPER_WITH_BUILDER
#include "core/blueprint/blueprint.h"
#include "core/session/event.h"
#include "core/session/session.h"
#include <optional>
#endif

namespace caliper_app {

void CaliperApp::start_ui_drivers() {
""" + script + "}\n\n" + text[start:].replace("callback above,", "window callback,"))
    startup.write_text(init.replace(script, "    start_ui_drivers();\n"))
    frame.write_text(text[:start].replace("#include <backends/imgui_impl_glfw.h>\n", "")
                     .replace('#include "core/session/event.h"\n', "") + "} // namespace caliper_app\n")
    header = app / "application.h"
    marker = "    void platform_button("
    header.write_text(header.read_text().replace(marker, "    void start_ui_drivers();\n" + marker))
    build = Path("CMakeLists.txt")
    entry = "    src/app/application/live.cpp\n"
    build.write_text(build.read_text().replace(entry, entry + "    src/app/application/ui_drivers.cpp\n"))


def demo_state():
    header = app / "application.h"
    text = header.read_text()
    fields = between(text, "    std::map<std::string, DemoFeatureProbe>", "#endif")
    header.write_text(text.replace(fields, "    DemoPythonState demo_python_;\n").replace("#include <map>\n", ""))
    probe = app / "demo_feature_probe.h"
    marker = "} // namespace caliper_app"
    probe.write_text(probe.read_text().replace(marker, """\
// Each demo selects one interpreter. Demos that use the same interpreter
// share its probe. A negative revision marks the initial unchecked state.
struct DemoPythonState {
    std::map<std::string, DemoFeatureProbe> probes;
    std::map<std::string, std::string> interpreters;
    int revision = -1;
};

""" + marker))
    for name in ("demos.cpp", "frame_loop.cpp", "application.cpp"):
        file = app / name
        file.write_text(file.read_text().replace("demo_feature_probes_", "demo_python_.probes")
                        .replace("demo_active_pythons_", "demo_python_.interpreters")
                        .replace("demo_agent_revision_", "demo_python_.revision"))


def frame_state():
    header = app / "application.h"
    text = header.read_text()
    fields = between(text, "    struct FrameTimes {", "    int autoattach_pid_")
    text = text.replace(fields, "")
    columns = between(text, "    // CALIPER_FRAME_LOG: the columns", "    void log_frame(")
    text = text.replace(columns, "    void start_frame_log();\n")
    startup = app / "application.cpp"
    init = startup.read_text()
    setup = between(init, "    // CALIPER_FRAME_LOG=<file>", "\n    return true;")
    init = init.replace(setup, "    start_frame_log();\n")
    startup.write_text(init.replace('#include "runtime/live/live_ui_driver.h"\n', ""))
    text = text.replace("    void log_frame();", "    void log_frame(FrameTrace& trace);")
    text = text.replace("    std::string pen_frame(int", "    std::string pen_frame(const FrameTrace& trace, int")
    text = text.replace("private:\n", "private:\n    struct FrameTrace;\n", 1)
    header.write_text(text)
    frame = app / "frame_loop.cpp"
    text = frame.read_text()
    pos = text.index("void CaliperApp::log_frame(")
    text = text[:pos] + "void CaliperApp::start_frame_log() {\n" + columns + setup + "}\n\n" + text[pos:]
    pos = text.index("void CaliperApp::run(")
    text = text[:pos] + """\
// One run owns the timing samples and the previous row of the frame log.
// A negative start time marks the first row. A negative CPU time means
// that the platform supplied no measurement.
struct CaliperApp::FrameTrace {
""" + fields + "};\n\n" + text[pos:]
    start = text.index("{\n", text.index("void CaliperApp::run(")) + 2
    text = text[:start] + "    FrameTrace trace;\n" + text[start:]
    text = text.replace("CaliperApp::log_frame()", "CaliperApp::log_frame(FrameTrace& trace)")
    text = text.replace("CaliperApp::pen_frame(int", "CaliperApp::pen_frame(const FrameTrace& trace, int")
    text = text.replace("pen_frame(dw,", "pen_frame(trace, dw,").replace("log_frame();", "log_frame(trace);")
    text = text.replace("FrameTimes{}", "FrameTrace::FrameTimes{}")
    declarations, body = text[:start], text[start:]
    for old, new in (("frame_times_", "current"), ("last_frame_top_", "previous_top"),
                     ("frame_no_", "number"), ("log_panel_", "panel"), ("log_scene_frames_", "scene_frames")):
        declarations = declarations.replace(old, new)
        body = body.replace(old, "trace." + new)
    text = declarations + body
    frame.write_text(text)


if __name__ == "__main__":
    move("application.cpp", "// --url: the stream", "// Creates the GLFW window",
         "live.cpp", "// The attach pane")
    move("instruments.cpp", "// The widget agent's settings take Escape", "// Text editing and popups",
         "frame_loop.cpp", "void CaliperApp::run(")
    drivers()
    demo_state()
    frame_state()
