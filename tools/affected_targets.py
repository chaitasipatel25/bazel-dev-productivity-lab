
#!/usr/bin/env python3
"""Select Bazel tests affected by Git changes."""

import argparse
import subprocess
import sys
from pathlib import Path


FULL_SUITE = ["//..."]

BUILD_CONFIG_FILES = {
    "BUILD",
    "BUILD.bazel",
    "MODULE.bazel",
    "MODULE.bazel.lock",
    "WORKSPACE",
    "WORKSPACE.bazel",
    ".bazelrc",
    ".bazelversion",
}

IGNORED_SUFFIXES = {".md", ".rst"}
IGNORED_FILES = {".gitignore", "LICENSE"}


def command(args, cwd):
    result = subprocess.run(
        args,
        cwd=cwd,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "Command failed")
    return result.stdout.strip()


def changed_files(repo, base):
    """Collect tracked changes and untracked files."""
    tracked = command(
        ["git", "diff", "--name-only", "--diff-filter=ACMRTUXB", base, "--"],
        repo,
    )
    deleted = command(
        ["git", "diff", "--name-only", "--diff-filter=D", base, "--"],
        repo,
    )
    untracked = command(
        ["git", "ls-files", "--others", "--exclude-standard"],
        repo,
    )

    files = set(filter(None, tracked.splitlines()))
    files.update(filter(None, untracked.splitlines()))
    deleted_files = set(filter(None, deleted.splitlines()))

    return sorted(files), deleted_files


def is_build_configuration(path):
    name = Path(path).name
    return (
        name in BUILD_CONFIG_FILES
        or name.endswith(".bzl")
    )


def is_documentation(path):
    file_path = Path(path)
    return (
        file_path.name in IGNORED_FILES
        or file_path.suffix.lower() in IGNORED_SUFFIXES
    )


def source_label(repo, relative_path):
    """Convert a source path into its Bazel label."""
    source = repo / relative_path

    if not source.is_file():
        raise ValueError(f"Source file does not exist: {relative_path}")

    package_dir = source.parent

    while package_dir != repo and not (
        (package_dir / "BUILD").exists()
        or (package_dir / "BUILD.bazel").exists()
    ):
        package_dir = package_dir.parent

    if package_dir == repo and not (
        (repo / "BUILD").exists()
        or (repo / "BUILD.bazel").exists()
    ):
        raise ValueError(f"No Bazel package owns: {relative_path}")

    package = package_dir.relative_to(repo).as_posix()
    target = source.relative_to(package_dir).as_posix()

    return f"//{package}:{target}" if package else f"//:{target}"


def affected_tests(repo, bazel, label):
    """Find test rules that reverse-depend on a source file."""
    expression = f'kind(".*_test rule", rdeps(//..., {label}))'

    output = command(
        [bazel, "query", expression],
        repo,
    )

    return set(filter(None, output.splitlines()))


def main():
    parser = argparse.ArgumentParser(
        description="Find Bazel tests affected by Git changes."
    )
    parser.add_argument(
        "--base",
        default="HEAD",
        help="Git revision to compare against (default: HEAD)",
    )
    parser.add_argument(
        "--bazel",
        default="bazel",
        help="Bazel executable (default: bazel)",
    )
    parser.add_argument(
        "--run",
        action="store_true",
        help="Run the selected tests instead of only printing the plan",
    )
    args = parser.parse_args()

    try:
        repo = Path(
            command(["git", "rev-parse", "--show-toplevel"], Path.cwd())
        )

        files, deleted_files = changed_files(repo, args.base)

        if not files:
            print("No changed files detected. No tests selected.")
            return 0

        print("Changed files:")
        for file in files:
            print(f"  {file}")

        # Changes to Bazel configuration can affect the entire graph.
        if any(is_build_configuration(f) for f in files):
            print("\nBazel configuration changed. Selecting full suite.")
            selected = FULL_SUITE

        # Deleted files and renames are handled conservatively.
        elif deleted_files:
            print("\nDeleted files detected. Selecting full suite.")
            selected = FULL_SUITE

        else:
            selected = set()
            unmapped = []

            for file in files:
                if is_documentation(file):
                    continue

                try:
                    label = source_label(repo, file)
                    tests = affected_tests(repo, args.bazel, label)

                    print(f"\n{file} -> {label}")
                    if tests:
                        for test in sorted(tests):
                            print(f"  {test}")
                        selected.update(tests)
                    else:
                        print("  No dependent test targets found.")

                except (ValueError, RuntimeError) as error:
                    print(f"\nCannot safely map {file}: {error}")
                    unmapped.append(file)

            if unmapped:
                print("\nSome files could not be mapped. Selecting full suite.")
                selected = FULL_SUITE

            elif not selected:
                print("\nNo affected tests found.")
                return 0

            else:
                selected = sorted(selected)

        print("\nSelected Bazel test targets:")
        for target in selected:
            print(f"  {target}")

        if args.run:
            print("\nRunning selected tests...")
            return subprocess.run(
                [args.bazel, "test", *selected],
                cwd=repo,
            ).returncode

        print("\nDry run only. Add --run to execute these tests.")
        return 0

    except (RuntimeError, FileNotFoundError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
