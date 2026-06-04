import os
import argparse

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DIRS = [
    os.path.join(SCRIPT_DIR, "google-maps", "polygons", "x18", "indoor"),
    os.path.join(SCRIPT_DIR, "google-maps", "polygons", "x18", "outdoor"),
]


def resolve_dirs(paths: list[str]) -> list[str]:
    resolved = []
    for p in paths:
        full = p if os.path.isabs(p) else os.path.join(SCRIPT_DIR, p)
        if not os.path.isdir(full):
            print(f"Skipping missing folder: {full}")
        else:
            resolved.append(full)
    return resolved


def rename_files(folders: list[str], find: str, replace: str, append: str, dry_run: bool = True):
    renamed = 0
    skipped = 0

    for folder in folders:
        for name in os.listdir(folder):
            if append:
                stem, ext = os.path.splitext(name)
                new_name = f"{stem}{append}{ext}"
            else:
                if find not in name:
                    skipped += 1
                    continue
                new_name = name.replace(find, replace)

            src = os.path.join(folder, name)
            dst = os.path.join(folder, new_name)
            print(f"{'[dry-run] ' if dry_run else ''}Rename: {name} -> {new_name}")
            if not dry_run:
                os.rename(src, dst)
            renamed += 1

    print(f"\n{'Would rename' if dry_run else 'Renamed'}: {renamed}, skipped: {skipped}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Rename dataset files by find-and-replace or appending a suffix.")
    parser.add_argument("--apply", action="store_true", help="Actually rename files (default: dry run)")
    parser.add_argument("--dir", metavar="PATH", nargs="+",
                        help="One or more folders to rename (relative to script or absolute). "
                             "Defaults to google-maps/polygons/x18/indoor and .../outdoor")

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--replace", nargs=2, metavar=("FIND", "REPLACE"),
                       help='Find and replace in filename, e.g. --replace "400x400" "x18_400x400"')
    group.add_argument("--append", metavar="SUFFIX",
                       help='Append string before file extension, e.g. --append "_v2"')

    args = parser.parse_args()

    folders = resolve_dirs(args.dir) if args.dir else DEFAULT_DIRS

    if args.replace:
        rename_files(folders, args.replace[0], args.replace[1], append="", dry_run=not args.apply)
    else:
        rename_files(folders, "", "", append=args.append, dry_run=not args.apply)

# # default (both indoor + outdoor under x18)
# python3 renamer.py --replace "400x400" "x18_400x400"

# # single folder, relative path
# python3 renamer.py --dir "google-maps/polygons/x18/indoor" --replace "400x400" "x18_400x400"

# # multiple folders
# python3 renamer.py --dir "google-maps/polygons/x18/indoor" "google-maps/polygons/x18/outdoor" --append "_v2"

# # absolute path also works
# python3 renamer.py --dir "/some/other/path" --replace "old" "new"
