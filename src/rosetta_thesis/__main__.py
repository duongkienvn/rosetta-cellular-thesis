import argparse
import json
from .paths import external_root, input_path, repository_root


def main():
    parser = argparse.ArgumentParser(description="Read-only data availability checks; no training command")
    parser.add_argument("--inventory", action="store_true", help="Check configured dataset paths without loading matrices")
    args = parser.parse_args()
    if args.inventory:
        manifest = json.loads((repository_root() / "data/manifests/datasets.json").read_text())
        for item in manifest:
            try:
                p = input_path(item["relative_path"])
                status = "AVAILABLE" if p.exists() else "MISSING"
            except (ValueError, OSError):
                status = "MISSING_OR_UNCONFIGURED"
            print(f'{item["id"]}: {status}')
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
