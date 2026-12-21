// Scene camera input uses the maximum travel over the entire press.
// The predicate owns no state, cannot fail and works on any thread.
#pragma once

namespace caliper_scene {

// Two points give the same click boundary as Caliper JS in CSS pixels.
inline constexpr float kCameraClickTolerance = 2.0f;

// Whether a press whose pointer went at most sqrt(max_distance_sqr) points from the press was a click.
inline bool camera_press_is_click(float max_distance_sqr) {
    return max_distance_sqr <= kCameraClickTolerance * kCameraClickTolerance;
}

}  // namespace caliper_scene
