"""Run the handbook's executable examples locally; no paid API calls."""
import argparse
import concurrent.futures
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
CATALOG = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selector = parser.add_mutually_exclusive_group()
    selector.add_argument("--lab", type=str.upper, choices=[x["id"] for x in CATALOG["labs"]])
    selector.add_argument("--chapter", type=int, choices=range(1, 31), metavar="1-30")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--timeout", type=int, default=90, help="seconds per exercise")
    parser.add_argument("--report", type=Path, help="write local JSON results")
    parser.add_argument("--list", action="store_true", help="list selected entrypoints only")
    args = parser.parse_args()
    if not 1 <= args.workers <= 8 or args.timeout <= 0:
        parser.error("workers must be between 1 and 8; timeout must be positive")
    if sys.flags.optimize:
        parser.error("do not run with -O: exercise assertions must be enabled")
    entries = CATALOG["labs"] + CATALOG["additional_scripts"]
    if args.lab:
        entries = [x for x in entries if x.get("id") == args.lab]
    elif args.chapter:
        entries = [x for x in entries if x["chapter"] == args.chapter]
    if not entries:
        print("This chapter is reading/interview practice; no standalone script.")
        return 0
    if args.list:
        for entry in entries:
            print(entry.get("id", "CODE"), entry["entrypoint"])
        return 0
    env = dict(os.environ, PYTHONOPTIMIZE="", PYTHONDONTWRITEBYTECODE="1",
               OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")

    def execute(entry):
        path = ROOT / entry["entrypoint"]
        start = time.monotonic()
        try:
            proc = subprocess.run([sys.executable, str(path)], cwd=path.parent,
                                  env=env, capture_output=True, text=True,
                                  timeout=args.timeout, encoding="utf-8", errors="replace")
            rc, stdout, stderr = proc.returncode, proc.stdout, proc.stderr
        except subprocess.TimeoutExpired as exc:
            rc, stdout, stderr = 124, str(exc.stdout or ""), "Timed out"
        except OSError as exc:
            rc, stdout, stderr = 1, "", str(exc)
        return dict(id=entry.get("id"), file=entry["entrypoint"], returncode=rc,
                    seconds=round(time.monotonic()-start, 3), stdout=stdout, stderr=stderr)

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(execute, entries))
    for result in results:
        print(f"{'PASS' if result['returncode'] == 0 else 'FAIL'}  "
              f"{result['id'] or 'CODE':4}  {result['file']} ({result['seconds']:.2f}s)")
        if result['returncode'] != 0 and result["stderr"]:
            print(result["stderr"].rstrip())
    passes = sum(x["returncode"] == 0 for x in results)
    print(f"RESULT: {passes}/{len(results)} passed")
    if args.report:
        args.report.write_text(json.dumps({"python": sys.version.split()[0],
                                           "passed": passes, "total": len(results),
                                           "results": results}, indent=2)+"\n", encoding="utf-8")
    return int(passes != len(results))


if __name__ == "__main__":
    raise SystemExit(main())
