#pragma once

#include "compute/device/external_memory.h"
#include "compute/devices_gen.h"

#include <caliper/tensor.h>
#include <functional>
#include <string>
#include <vector>

namespace caliper::device {

constexpr int dlpack_type(CaliperDeviceKind kind) {
    const auto* row = description(kind);
    return row ? row->dlpack : 0;  // DLPack reserves zero outside DLDeviceType
}

struct Info {
    int index;
    std::string name;
    uint64_t total_bytes;
    uint64_t free_bytes_hint;  // device.v1 uses zero when the driver cannot report it
    bool unified_memory;
};

struct Capabilities {
    bool shared_segments;  // a browser cannot open another process's storage
    bool wraps_in_place;
    bool stream_ordered;
};

struct SegmentSpec {
    std::string name;  // the producer publishes this name after initialization
    uint64_t bytes;
    int index;
};

// DLPack data is the storage base. The binding checks shape and strides and
// supplies the byte span of the view.
struct TensorMemory {
    int dlpack;
    int index;
    void* data;
    uint64_t byte_offset;
    uint64_t bytes;
    std::shared_ptr<void> owner;
};

struct Segment {
    ExternalMemory memory;
    void* data;          // DLPack address or object, which can differ from the graphics handle
    void* host_pointer;  // CPU address of the view, null for device-only storage
    uint64_t offset;     // view within the external allocation
    uint64_t bytes;
};

enum class ReadStatus { Pending, Complete, Failed };

class Read {
public:
    // Destruction drains outstanding work before it releases the slot owner.
    virtual ~Read() = default;
    virtual ReadStatus poll() = 0;
    virtual bool wait() = 0;
};

struct ReadSpec {
    ExternalSync ready;  // producer completion
    void* stream;        // consumer queue, null for synchronous reads
    // Submit after the producer fence. The returned Read covers all submitted work.
    std::function<bool(const Segment&, void* stream)> submit;
};

class DeviceAdapter {
public:
    virtual ~DeviceAdapter() = default;
    virtual CaliperDeviceKind kind() const = 0;
    virtual std::vector<Info> probe() const = 0;
    virtual Capabilities capabilities(int index) const = 0;

    virtual std::unique_ptr<Segment> create_segment(const SegmentSpec&, std::string& error) = 0;
    virtual std::unique_ptr<Segment> open_segment(const SegmentSpec&, std::string& error) = 0;
    virtual std::unique_ptr<Segment> wrap_tensor(const TensorMemory&, std::string& error) = 0;
    virtual std::unique_ptr<Read> read(const Segment&, const ReadSpec&, std::string& error) = 0;

    // A backend without a matching import needs a host copy. Both buffers
    // must cover the segment's byte span, as in the producer storage calls.
    virtual bool copy_to_host(const Segment&, void* destination, std::string& error) = 0;
    virtual bool copy_from_host(const void* source, Segment&, std::string& error) = 0;
};

// An ABI kind can exist on a platform without its adapter.
DeviceAdapter* find(CaliperDeviceKind kind);

}  // namespace caliper::device
