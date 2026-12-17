"""Execute one frozen evaluation in its own cancellable process group."""

import argparse

import json
from env.runtime import flash1017
from env.runtime.results_layout import run_directory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--workers", type=int, required=True)
    parser.add_argument("--retry-failed", action="store_true")
    args = parser.parse_args()
    path = run_directory(args.root, args.run_id)
    flash1017.configure_worker(json.loads((path / "run.json").read_text()))
    from env.runtime.evaluation import EvaluationManager
    EvaluationManager(args.root, None, None)._execute(args.run_id, args.workers, args.retry_failed)


if __name__ == "__main__":
    main()
