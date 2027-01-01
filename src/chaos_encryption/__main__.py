"""Command line:  python -m chaos_encryption {keygen,encrypt,decrypt} ..."""
import argparse
import sys
from pathlib import Path

from .encryption import AuthenticationError, decrypt, encrypt, generate_key


def main(argv=None):
    parser = argparse.ArgumentParser(prog="chaos_encryption", description="STL-128 (academic, not for real secrets)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("keygen").add_argument("keyfile", type=Path)
    for name in ("encrypt", "decrypt"):
        p = sub.add_parser(name)
        p.add_argument("keyfile", type=Path)
        p.add_argument("input", type=Path)
        p.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.cmd == "keygen":
            with open(args.keyfile, "x") as fh:  # refuse to overwrite an existing key
                fh.write(generate_key().hex() + "\n")
            args.keyfile.chmod(0o600)
        else:
            key = bytes.fromhex(args.keyfile.read_text().strip())
            f = encrypt if args.cmd == "encrypt" else decrypt
            args.output.write_bytes(f(key, args.input.read_bytes()))
    except (OSError, ValueError, AuthenticationError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
