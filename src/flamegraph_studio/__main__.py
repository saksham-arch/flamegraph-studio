import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys

from .folded import (
    diff_call_path_shares,
    diff_depth_shares,
    diff_folded,
    diff_frame_shares,
    diff_leaf_shares,
    diff_stack_shares,
    parse_folded,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect folded stack data")
    parser.add_argument("path", type=Path)
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument(
        "--path-depth", type=int, default=2, help="depth for hot call-path prefixes"
    )
    parser.add_argument("--compare", type=Path, help="candidate folded stacks")
    args = parser.parse_args()
    if args.compare == Path("-") and args.path == Path("-"):
        parser.error("baseline and candidate cannot both read from stdin")
    if args.path == Path("-"):
        stacks = parse_folded(sys.stdin)
    else:
        with args.path.open(encoding="utf-8") as source:
            stacks = parse_folded(source)
    if args.compare is not None:
        if args.compare == Path("-"):
            candidate = parse_folded(sys.stdin)
        else:
            with args.compare.open(encoding="utf-8") as source:
                candidate = parse_folded(source)
        baseline_depth = stacks.depth_summary()
        candidate_depth = candidate.depth_summary()
        payload = {
            "baseline_total_weight": stacks.total_weight,
            "candidate_total_weight": candidate.total_weight,
            "baseline_stack_depth": asdict(baseline_depth),
            "candidate_stack_depth": asdict(candidate_depth),
            "weighted_mean_depth_change": (
                candidate_depth.weighted_mean_depth
                - baseline_depth.weighted_mean_depth
            ),
            "stack_depth_share_changes": [
                asdict(item) for item in diff_depth_shares(stacks, candidate)
            ],
            "largest_stack_changes": [
                asdict(item) for item in diff_folded(stacks, candidate, args.top)
            ],
            "largest_stack_share_changes": [
                asdict(item)
                for item in diff_stack_shares(stacks, candidate, args.top)
            ],
            "largest_frame_share_changes": [
                asdict(item)
                for item in diff_frame_shares(stacks, candidate, args.top)
            ],
            "largest_leaf_share_changes": [
                asdict(item)
                for item in diff_leaf_shares(stacks, candidate, args.top)
            ],
            "largest_call_path_share_changes": [
                asdict(item)
                for item in diff_call_path_shares(
                    stacks,
                    candidate,
                    args.path_depth,
                    args.top,
                )
            ],
        }
    else:
        payload = {
            "stack_count": len(stacks.stacks),
            "total_weight": stacks.total_weight,
            "stack_depth": asdict(stacks.depth_summary()),
            "stack_depth_histogram": [
                asdict(bucket) for bucket in stacks.depth_histogram()
            ],
            "hottest_leaves": [asdict(item) for item in stacks.hottest_leaves(args.top)],
            "hottest_frames": [asdict(item) for item in stacks.hottest_frames(args.top)],
            "hottest_call_paths": [
                asdict(item)
                for item in stacks.hottest_call_paths(args.path_depth, args.top)
            ],
        }
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
