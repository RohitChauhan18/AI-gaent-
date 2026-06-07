import argparse
import os
import subprocess
from typing import List
from .reviewer import ReviewEngine


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Code Review Agent: review local git diffs or files"
    )
    parser.add_argument(
        "--diff",
        action="store_true",
        help="Review files changed in the current git diff"
    )
    parser.add_argument(
        "--base",
        default="HEAD~1",
        help="Base commit or branch for the diff (default: HEAD~1)"
    )
    parser.add_argument(
        "--path",
        help="Path to a file or directory to review"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show verbose diagnostics"
    )
    return parser.parse_args()


def get_git_changed_files(base: str) -> List[str]:
    result = subprocess.run(
        ["git", "diff", "--name-only", base],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"Unable to read git diff from base {base}: {result.stderr.strip()}"
        )
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def expand_paths(path: str) -> List[str]:
    if os.path.isfile(path):
        return [path]
    files = []
    for root, _, filenames in os.walk(path):
        for name in filenames:
            files.append(os.path.join(root, name))
    return files


def main() -> None:
    args = parse_args()
    engine = ReviewEngine()

    if args.diff:
        paths = get_git_changed_files(args.base)
        if not paths:
            print("No changed files found in git diff.")
            return
    elif args.path:
        paths = expand_paths(args.path)
    else:
        print("Please specify --diff or --path to review.")
        return

    for path in paths:
        if not os.path.exists(path):
            print(f"Skipping missing path: {path}")
            continue
        result = engine.review_path(path)
        engine.print_result(result, verbose=args.verbose)

if __name__ == "__main__":
    main()
