// Session checks for Luau pieces. Each call borrows its input and returns
// owned results. The immutable table is safe to use on any thread.
#pragma once

#include <string>
#include <string_view>
#include <vector>

namespace caliper_builder {

struct LuauFinding {
    std::string code;
    std::string message;
    int line;
    int column;
};

struct LuauAnalysis {
    std::vector<LuauFinding> lint;
    bool has_geometric_view;
    bool has_continuous_gesture;
    bool reads_cursor;
    std::vector<std::string> slider_written_states;
    std::vector<std::string> state_keys_read_for_geometry;
    std::vector<std::string> state_keys_read;
};

struct LuauChecks {
    // The standalone builder has no Luau compiler. It can still check
    // the frame times that a host reports.
    LuauAnalysis (*analyze)(std::string_view source);
    double quality_frame_ms;
    std::string (*frame_warning)(const std::string& panel, double frame_ms, double cap_ms);
};

// Link one provider per host. A missing provider must fail the link,
// because a session must never silently omit checks in a full build.
extern const LuauChecks luau_checks;

}  // namespace caliper_builder
