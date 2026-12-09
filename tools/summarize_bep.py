
#!/usr/bin/env python3
"""Extract build and test metrics from Bazel JSON BEP."""

import json
import sys
from collections import Counter
from pathlib import Path


def as_int(value):
    """Convert BEP numeric strings to integers."""
    return int(value) if value is not None else 0


def summarize(path):
    events = []

    with Path(path).open() as file:
        for line in file:
            if line.strip():
                events.append(json.loads(line))

    test_results = [
        event["testResult"]
        for event in events
        if "testResult" in event
    ]

    test_summaries = [
        event["testSummary"]
        for event in events
        if "testSummary" in event
    ]

    finished_event = next(
        (event["finished"] for event in events if "finished" in event),
        {},
    )

    build_metrics = next(
        (event["buildMetrics"] for event in events if "buildMetrics" in event),
        {},
    )

    action_summary = build_metrics.get("actionSummary", {})
    cache_stats = action_summary.get("actionCacheStatistics", {})
    timing = build_metrics.get("timingMetrics", {})

    statuses = Counter(
        result.get("status", "UNKNOWN")
        for result in test_results
    )

    metrics = {
        "event_count": len(events),
        "build_success": finished_event.get("overallSuccess"),
        "actions_executed": as_int(
            action_summary.get("actionsExecuted")
        ),
        "cache_hits": as_int(cache_stats.get("hits")),
        "cache_misses": as_int(cache_stats.get("misses")),
        "wall_time_ms": as_int(timing.get("wallTimeInMs")),
        "analysis_time_ms": as_int(
            timing.get("analysisPhaseTimeInMs")
        ),
        "execution_time_ms": as_int(
            timing.get("executionPhaseTimeInMs")
        ),
        "test_result_attempts": len(test_results),
        "test_summary_count": len(test_summaries),
        "test_statuses": dict(statuses),
    }

    output = Path("bazel-metrics.json")
    output.write_text(json.dumps(metrics, indent=2) + "\n")

    print("\nBazel Build Metrics")
    print("-------------------")
    print(f"Events processed:       {metrics['event_count']}")
    print(f"Build successful:       {metrics['build_success']}")
    print(f"Actions executed:       {metrics['actions_executed']}")
    print(f"Cache hits:              {metrics['cache_hits']}")
    print(f"Cache misses:            {metrics['cache_misses']}")
    print(f"Wall time:               {metrics['wall_time_ms']} ms")
    print(f"Analysis time:           {metrics['analysis_time_ms']} ms")
    print(f"Execution time:          {metrics['execution_time_ms']} ms")
    print(f"Test result attempts:    {metrics['test_result_attempts']}")
    print(f"Test summaries:          {metrics['test_summary_count']}")
    print(f"Test statuses:           {dict(statuses)}")
    print(f"\nMetrics written to: {output}")

    return metrics


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python tools/summarize_bep.py bep.json")
        sys.exit(1)

    summarize(sys.argv[1])
