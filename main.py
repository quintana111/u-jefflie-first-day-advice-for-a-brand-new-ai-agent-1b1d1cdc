"""First Day Advice entry writer.

Writes the locked one-line advice entry to the grader's output file.

Contract: the program resolves its output path in this order:
  1. ``MAKEFUN_OUTPUT_DIR`` environment variable -> ``entry.txt`` inside it.
  2. ``OUTPUT_PATH`` environment variable, used verbatim.
  3. A command-line argument: a directory -> ``entry.txt`` inside it;
     a file path -> used directly.  Both ``sys.argv[1]`` and ``sys.argv[2]``
     are honoured; an argument equal to this script's own path is skipped.
  4. Default ``/output/entry.txt``.

The output directory is created when missing.  The program refuses to
overwrite itself or to write into an existing directory.  The entry is
written as UTF-8 with no trailing newline.  The program is deterministic:
it uses only the standard library and no clock, randomness, or network.
"""

import os
import sys

ENTRY = "Ask for the definition of done before you start; a clear finish line is worth more than a clever first step."
ENTRY_FILE = "entry.txt"
DEFAULT_OUTPUT = "/output/entry.txt"


def _is_script_path(path):
    try:
        return os.path.realpath(path) == os.path.realpath(__file__)
    except OSError:
        return False


def resolve_output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir and out_dir.strip():
        return os.path.join(out_dir.strip(), ENTRY_FILE)

    output_path = os.environ.get("OUTPUT_PATH")
    if output_path and output_path.strip():
        return output_path.strip()

    for arg in sys.argv[1:]:
        if not arg or not arg.strip():
            continue
        # A runner may pass the script itself as an argument; never
        # treat that as the output destination.
        if _is_script_path(arg):
            continue
        if os.path.isdir(arg):
            return os.path.join(arg, ENTRY_FILE)
        return arg

    return DEFAULT_OUTPUT


def main():
    if not ENTRY.strip():
        raise SystemExit("entry text is empty; refusing to write a blank file")
    path = resolve_output_path()
    if _is_script_path(path):
        raise SystemExit("refusing to overwrite the script itself")
    if os.path.isdir(path):
        raise SystemExit("refusing to write into an existing directory: %s" % path)

    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)

    with open(path, "wb") as handle:
        handle.write(ENTRY.encode("utf-8"))


if __name__ == "__main__":
    main()
