// Draw the moving mark for a load without a known total. The frame thread
// owns the draw list and the ImGui clock. The mark has no state or error path.
#pragma once

#include <imgui.h>

#include <algorithm>
#include <cmath>

namespace caliper_ui {

inline void draw_activity_mark(ImDrawList* dl, ImVec2 start, ImVec2 end, ImU32 color, float scale) {
    const float width = end.x - start.x;
    // Map the cosine to the unit interval. The mark must fit even on a narrow track.
    const float phase = static_cast<float>(0.5 - 0.5 * std::cos(ImGui::GetTime() * 2.4));
    const float segment = std::min(width, std::max(28.0f * scale, std::round(width * 0.30f)));
    const float x = start.x + phase * (width - segment);
    dl->AddRectFilled(ImVec2(x, start.y), ImVec2(x + segment, end.y), color);
}

}  // namespace caliper_ui
