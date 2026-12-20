"""CLI: score one password or a file of them (never prints the passwords)."""

from __future__ import annotations

import argparse
import getpass
import json
import sys
from pathlib import Path

from .score import evaluate


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pw-strength", description="قيّم قوة كلمة السر")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--password", help="(يفضل استخدام --stdin أو الملف)")
    group.add_argument("--file", help="ملف فيه كلمة سر في كل سطر")
    group.add_argument("--prompt", action="store_true", help="اطلبها من غير ما تبان")
    args = parser.parse_args(argv)

    if args.file:
        path = Path(args.file)
        if not path.exists():
            print(f"الملف مش موجود: {path}", file=sys.stderr)
            return 2
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                result = evaluate(line).as_dict()
                print(json.dumps({**result, "length": len(line)}, ensure_ascii=False))
        return 0

    if args.prompt or not args.password:
        password = getpass.getpass("كلمة السر: ")
    else:
        password = args.password
    print(json.dumps(evaluate(password).as_dict(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
