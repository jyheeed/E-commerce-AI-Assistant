"""Plot an existing measured development run; fixtures and failed runs are refused."""

import argparse
from pathlib import Path

from ecommerce_assistant.evaluation.plotting import plot_retrieval_results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    outputs = plot_retrieval_results(args.input_dir, args.output_dir or args.input_dir / "plots")
    for path in outputs:
        print(path)


if __name__ == "__main__":
    main()
