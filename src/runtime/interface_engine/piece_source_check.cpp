// Register the manifest check for native and browser hosts. Each call
// owns its compiler result and returns only the first diagnostic.
#include "compute/programs/pieces.h"
#include "runtime/interface_engine/ui_vm.h"

namespace caliper_builder::programs {
namespace {

// Verdict reserves zero for an unknown source location.
std::uint32_t position(int value) {
    return value > 0 ? static_cast<std::uint32_t>(value) : 0u;
}

Verdict check_source(std::string_view source, std::string_view piece) {
    // The compiler reads the entire untrusted file. Use its source budget.
    const auto result = caliper_ui::check_and_compile_ui_piece(source, caliper_ui::limits::kSourceBytesMax, piece);
    if (result.ok()) return {};
    const auto& error = result.diagnostic;
    return {error.code, error.message, "ui.luau", position(error.line), position(error.column)};
}

}  // namespace

LuauSourceCheck* const check_luau_source = check_source;

}  // namespace caliper_builder::programs
