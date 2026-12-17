import argparse
import json
from .paths import external_root, input_path, repository_root


def main():
    parser = argparse.ArgumentParser(description="Read-only data availability checks; no training command")
    parser.add_argument("--inventory", action="store_true", help="Check configured dataset paths without loading matrices")
    parser.add_argument('--validate-config', metavar='TOML', help='Validate execution settings without running experiments')
    args = parser.parse_args()
    if args.validate_config:
        from .config import load_config
        config = load_config(args.validate_config)
        print(json.dumps({'status':'VALID', 'protocol_id':config.protocol_id,
                          'authorization':config.authorization.status, 'max_fits':config.resources.max_fits}))
    elif args.inventory:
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
