#pragma once
// The job system sends complete states to the session event stream. A worker
// holds a weak reference because it can outlive its workspace. Implementations
// accept calls on any thread and discard reports after close.
#include "core/events_gen.h"

namespace caliper_builder {

class JobEventSink {
public:
    virtual ~JobEventSink() = default;
    virtual void report(const JobEvent& job) = 0;
    // A clear removes the job from the current state. Its history stays in the ring.
    virtual void forget_job(std::uint64_t id) = 0;
};

}  // namespace caliper_builder
