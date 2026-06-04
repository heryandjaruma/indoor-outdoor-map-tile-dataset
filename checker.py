import os
import csv
import argparse
import glob

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LOCATIONS_CSV = os.path.join(SCRIPT_DIR, "locations.csv")
LABEL = {"i": "indoor", "o": "outdoor"}


def find_dataset_dirs(root: str) -> list[str]:
    """Return all subdirectories of root that contain indoor/ and outdoor/ subfolders."""
    dirs = []
    for entry in sorted(os.listdir(root)):
        path = os.path.join(root, entry)
        if os.path.isdir(path) and os.path.isdir(os.path.join(path, "indoor")):
            dirs.append(path)
    return dirs


def file_exists(folder: str, lat: str, lng: str, label: str) -> bool:
    prefix = f"{lat}_{lng}_{label}"
    return bool(glob.glob(os.path.join(folder, f"{prefix}*")))


def check_duplicates(csv_path: str):
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f, skipinitialspace=True)
        rows = list(reader)

    seen = {}
    for i, row in enumerate(rows, start=2):  # +2: 1-indexed + header row
        key = (row["lat"].strip(), row["lng"].strip(), row["io"].strip())
        seen.setdefault(key, []).append(i)

    duplicates = {k: lines for k, lines in seen.items() if len(lines) > 1}

    if duplicates:
        print(f"Found {len(duplicates)} duplicate entry/entries in {os.path.basename(csv_path)}:\n")
        for (lat, lng, io), lines in duplicates.items():
            print(f"  {lat}, {lng}, {io}  (rows: {', '.join(map(str, lines))})")
    else:
        print("No duplicates found.")

    return duplicates


def check(dataset_dirs: list[str], csv_path: str):
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f, skipinitialspace=True)
        rows = list(reader)

    # Deduplicate by (lat, lng, io)
    seen = set()
    locations = []
    for row in rows:
        key = (row["lat"].strip(), row["lng"].strip(), row["io"].strip())
        if key not in seen:
            seen.add(key)
            locations.append(key)

    print(f"Checking {len(locations)} unique locations across {len(dataset_dirs)} dataset(s):\n")
    for d in dataset_dirs:
        print(f"  {os.path.relpath(d, SCRIPT_DIR)}")
    print()

    total_missing = 0

    for dataset in dataset_dirs:
        missing = []
        for lat, lng, io in locations:
            if io not in LABEL:
                continue
            label = LABEL[io]
            folder = os.path.join(dataset, label)
            if not file_exists(folder, lat, lng, label):
                missing.append((lat, lng, io))

        rel = os.path.relpath(dataset, SCRIPT_DIR)
        if missing:
            print(f"[{rel}] {len(missing)} missing:")
            for lat, lng, io in missing:
                print(f"  {lat}, {lng}, {io}")
            print()
        else:
            print(f"[{rel}] all present\n")

        total_missing += len(missing)

    print(f"Total missing: {total_missing}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Audit locations.csv and dataset files.")
    parser.add_argument("--csv", default=LOCATIONS_CSV, help="Path to locations CSV (default: locations.csv)")
    parser.add_argument("--dir", metavar="PATH", nargs="+",
                        help="Dataset directories to check (default: all dirs with indoor/outdoor subfolders)")

    sub = parser.add_subparsers(dest="command")
    sub.add_parser("missing", help="Check which CSV entries have no corresponding file in the dataset")
    sub.add_parser("duplicates", help="Check for duplicate entries in the CSV")

    args = parser.parse_args()
    command = args.command or "missing"

    if command == "duplicates":
        check_duplicates(args.csv)
    else:
        if args.dir:
            dirs = [d if os.path.isabs(d) else os.path.join(SCRIPT_DIR, d) for d in args.dir]
        else:
            dirs = find_dataset_dirs(SCRIPT_DIR)

        if not dirs:
            print("No dataset directories found.")
        else:
            check(dirs, args.csv)

# # Check for duplicate entries in the CSV
# python3 checker.py duplicates

# # Check for missing dataset files (existing behaviour, now explicit)
# python3 checker.py missing

# # Both commands respect --csv and --dir
# python3 checker.py --csv other.csv duplicates
