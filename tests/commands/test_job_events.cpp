// A headless session reads the real job system through events.wait. The test
// thread drains its queue. Each worker signals completion through the ring and
// holds no session pointer. The command registry checks every result schema.
#include "core/events_json.gen.h"
#include "core/jobs/job_system.h"
#include "core/session/tests/helpers.h"

#include <future>
#include <stdexcept>

using namespace caliper_builder;
using nlohmann::json;

namespace {

struct Bench {
    std::shared_ptr<EventRing> ring;
    std::unique_ptr<Session> session;
    caliper_host::JobSystem jobs;

    explicit Bench(const std::string& name, std::size_t capacity = EventRing::kCapacity)
        : ring(std::make_shared<EventRing>(capacity)) {
        jobs.set_events(ring);
        SessionOptions options;
        options.events = ring;
        session = session_test::open_session(session_test::fresh_dir(name), std::move(options));
    }

    json read(json args) {
        CommandInvocation call;
        call.name = "events.wait";
        call.origin = CommandOrigin::api;
        call.args = std::move(args);
        auto answer = session->queue().submit(std::move(call));
        session->queue().drain();
        auto result = answer.get();
        REQUIRE_MESSAGE(result.ok, result.error.message);
        return result.result;
    }

    // Advance only on matching publications. A batch can contain several
    // transitions because the worker and the command drain run independently.
    std::vector<JobEvent> through_end(std::uint64_t id, std::uint64_t cursor = 0) {
        std::vector<JobEvent> states;
        const EventFilter filter{{EventKind::job}, {}};
        do {
            REQUIRE(ring->wait(cursor, filter));
            const auto reply = read({{"cursor", cursor}, {"kinds", {event_kind_name(EventKind::job)}}});
            REQUIRE(reply.at("lost") == 0);
            REQUIRE_FALSE(reply.at("events").empty());
            for (const auto& event : reply.at("events")) {
                auto job = event.get<JobEvent>();
                REQUIRE(job.job == id);
                states.push_back(std::move(job));
            }
            cursor = reply.at("cursor");
        } while (states.back().state == JobState::Accepted || states.back().state == JobState::Started ||
                 states.back().state == JobState::Progress);
        return states;
    }
};

}  // namespace

TEST_CASE("events.wait reports an ordered job with one result even after the worker exits") {
    Bench bench("job-result");
    std::promise<void> exited;
    auto id = bench.jobs.submit("export", [](void* user, const CaliperJobControl* control) {
        static_cast<std::promise<void>*>(user)->set_value_at_thread_exit();
        control->progress(control, 1.0f, "written");
    }, &exited);
    REQUIRE(id);
    const auto states = bench.through_end(id);
    exited.get_future().wait();
    // A final read after thread exit also catches any second end.
    CHECK(bench.read(json::object()).at("events").size() == states.size());
    REQUIRE(states.size() == 4);  // Acceptance, start, one report, one end.
    CHECK(states[0].state == JobState::Accepted);
    CHECK(states[1].state == JobState::Started);
    CHECK(states[2].state == JobState::Progress);
    CHECK(states[2].message == "written");
    CHECK(states[3].state == JobState::Done);
    CHECK(states[3].message == "written");
    bench.jobs.clear_finished();
    CHECK(bench.read({{"snapshot", true}}).at("events").empty());
}

TEST_CASE("a late reader receives current state after rollover and resumes at the same cursor") {
    // One slot forces the app state out of history when the job starts.
    Bench bench("job-late", 1);
    const AppEvent app{AppPage::Live, "demo", {}, true, "source", "run-id"};
    bench.ring->report(app);
    std::promise<void> entered;
    std::promise<void> release;
    auto submitted = bench.jobs.submit("held", [&entered, resume = release.get_future().share()] {
        entered.set_value();
        resume.wait();
    });
    REQUIRE(submitted.refusal.empty());
    entered.get_future().wait();
    const auto snapshot = bench.read({{"snapshot", true}});
    release.set_value();
    REQUIRE(snapshot.at("events").size() == 2);  // One app and one job.
    CHECK(snapshot.at("events")[0].get<AppEvent>().attachment == app.attachment);
    CHECK(snapshot.at("events")[1].get<JobEvent>().state == JobState::Started);
    const auto rest = bench.through_end(submitted.id, snapshot.at("cursor"));
    REQUIRE(rest.size() == 1);
    CHECK(rest.front().state == JobState::Done);
}

TEST_CASE("events.wait reports cancellation only after the callback returns") {
    Bench bench("job-cancel");
    std::promise<void> release;
    auto submitted = bench.jobs.submit("cancel", [resume = release.get_future().share()] { resume.wait(); });
    REQUIRE(submitted.refusal.empty());
    bench.jobs.request_cancel(submitted.id);
    const auto pending = bench.read({{"snapshot", true}});
    release.set_value();
    const auto before = pending.at("events").at(0).get<JobEvent>();
    CHECK((before.state == JobState::Accepted || before.state == JobState::Started));
    const auto states = bench.through_end(submitted.id);
    REQUIRE(states.size() == 3);  // No progress reports before the end.
    CHECK(states.back().state == JobState::Cancelled);
    CHECK_FALSE(states.back().reason.empty());
}

TEST_CASE("events.wait carries the worker failure reason") {
    Bench bench("job-failed");
    auto submitted = bench.jobs.submit("read", [] { throw std::runtime_error("Missing input"); });
    REQUIRE(submitted.refusal.empty());
    const auto states = bench.through_end(submitted.id);
    REQUIRE(states.size() == 3);  // No progress reports before the end.
    CHECK(states.back().state == JobState::Failed);
    CHECK(states.back().reason.find("Missing input") != std::string::npos);
    const auto late = bench.read({{"snapshot", true}});
    REQUIRE(late.at("events").size() == 1);
    CHECK(late.at("events")[0].get<JobEvent>().reason == states.back().reason);
}

TEST_CASE("an app event replaces the entire attachment and repeated frames add no change") {
    Bench bench("app-change");
    AppEvent app{AppPage::Blueprint, "demo", "model", true, "source", "run-id"};
    bench.ring->report(app);
    const auto initial = bench.read({{"snapshot", true}});
    bench.ring->report(app);
    bench.ring->report(AppEvent{AppPage::Landing, "demo", {}, false, {}, {}});
    const auto changes = bench.read({{"cursor", initial.at("cursor")}, {"kinds", {event_kind_name(EventKind::app)}}});
    REQUIRE(changes.at("events").size() == 1);
    const auto after = changes.at("events")[0].get<AppEvent>();
    CHECK(after.page == AppPage::Landing);
    CHECK_FALSE(after.attached);
    CHECK(after.attachment.empty());
    CHECK(after.run.empty());
    CHECK(after.instrument.empty());
}

TEST_CASE("a child job can send its final progress and result together") {
    Bench bench("job-child-result");
    caliper_host::JobSystem::JobView view;
    view.label = "worker";
    view.running = true;
    const auto id = bench.jobs.add_remote_view(view);
    REQUIRE(id);
    view.progress = 1.0f;  // The child finished all the work before its next update.
    view.message = "complete";
    view.running = false;
    bench.jobs.update_remote_view(id, view);
    const auto states = bench.through_end(id);
    REQUIRE(states.size() == 4);  // Acceptance, start, last progress and result.
    CHECK(states[2].state == JobState::Progress);
    CHECK(states[2].progress == view.progress);
    CHECK(states[3].state == JobState::Done);
    CHECK(states[3].message == view.message);
}

TEST_CASE("a child job confirms cancellation once even if its process disconnects") {
    Bench bench("job-child");
    caliper_host::JobSystem::JobView view;
    view.label = "worker";
    view.running = true;
    const auto id = bench.jobs.add_remote_view(view);
    REQUIRE(id);
    bench.jobs.request_cancel(id);
    REQUIRE(bench.jobs.update_remote_view(id, view));
    view.running = false;
    view.cancelled = true;
    bench.jobs.update_remote_view(id, view);
    bench.jobs.disconnect_remote_view(id);
    const auto states = bench.through_end(id);
    REQUIRE(states.size() == 3);  // An unchanged status request adds no progress.
    CHECK(states.back().state == JobState::Cancelled);
}
