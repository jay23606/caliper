// Register the session checks at link time. The engine owns the limits and
// diagnostic text. No VM state or borrowed data leaves a call.
#include "core/session/luau_checks.h"
#include "runtime/interface_engine/ui_frame_diagnostics.h"
#include "runtime/interface_engine/ui_limits.h"

#if defined(CALIPER_HAVE_UI_VM)
#include "runtime/interface_engine/ui_vm.h"
#include <utility>
#endif

namespace caliper_builder {
namespace {

#if defined(CALIPER_HAVE_UI_VM)
LuauAnalysis analyze(std::string_view source) {
    auto result = caliper_ui::analyze_ui_piece(source);
    LuauAnalysis summary{
        {}, result.has_geometric_view,
        result.has_continuous_gesture || result.has_continuous_ui_gesture,
        result.reads_cursor, std::move(result.slider_written_states),
        std::move(result.state_keys_read_for_geometry), std::move(result.state_keys_read)};
    for (auto& f : result.lint)
        summary.lint.push_back({std::move(f.code), std::move(f.message), f.line, f.column});
    return summary;
}
#endif

std::string frame_warning(const std::string& panel, double frame_ms, double cap_ms) {
    return caliper_ui::slow_frame_warning("Panel", panel, "host-reported", frame_ms, cap_ms);
}

}  // namespace

const LuauChecks luau_checks{
#if defined(CALIPER_HAVE_UI_VM)
    analyze,
#else
    nullptr,  // The standalone builder links no Luau compiler.
#endif
    caliper_ui::limits::kQualityFrameMs,  // One display interval at 60 Hz, per piece_ui_frame_ms_max.
    frame_warning};

}  // namespace caliper_builder
