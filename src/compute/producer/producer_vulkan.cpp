// The headless Linux producer uses the shared runtime and private CUDA descriptors.
#define CALIPER_PRODUCER_VULKAN 1
#define CALIPER_PRODUCER_POOL
#include "compute/producer/producer_runtime.inc"
