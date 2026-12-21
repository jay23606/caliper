// Register the session checks at link time. No VM state or borrowed data leaves a call.
#include "core/session/luau_checks.h"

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

}  // namespace

const LuauChecks luau_checks{
#if defined(CALIPER_HAVE_UI_VM)
    analyze,
#else
    nullptr,  // The standalone builder links no Luau compiler.
#endif
};

}  // namespace caliper_builder
