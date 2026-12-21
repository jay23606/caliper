#pragma once
// program.read of design/programmable-graphics.md, Program Commands: the
// elements of a published resource of a program at a step, from the kept
// versions of the step history. Not built yet: it answers program.not_built.
#include <core/commands/registry.h>
#include <core/blueprint/blueprint.h>

namespace caliper_builder {

class StepHistory;

// Answers program.read. `blueprint` is a copy of the open blueprint; `history` is the
// session's step history. Defined in resource_commands.cpp.
CommandOutput resource_command(const CommandContext& context, const blueprint::Blueprint& blueprint, const StepHistory& history);

}  // namespace caliper_builder
