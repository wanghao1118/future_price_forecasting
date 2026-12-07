"""Execute one frozen evaluation in its own cancellable process group."""

import argparse

from env.runtime.evaluation import EvaluationManager


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--workers", type=int, required=True)
    parser.add_argument("--retry-failed", action="store_true")
    args = parser.parse_args()
    EvaluationManager(args.root, None, None)._execute(args.run_id, args.workers, args.retry_failed)


if __name__ == "__main__":
    main()
