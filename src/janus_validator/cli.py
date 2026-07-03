"""Command-line entry point. Exits non-zero when export is BLOCKED, so the
gate can run in CI exactly as the paper's 'export blocks' language requires."""
import argparse
import sys

from .validator import load_bundle, validate


def main(argv=None):
    p = argparse.ArgumentParser(prog="janus-validate",
                                description="Run JANUS quality gates over an artefact bundle.")
    p.add_argument("bundle_dir", help="directory containing JANUS *.json artefacts")
    args = p.parse_args(argv)
    bundle = load_bundle(args.bundle_dir)
    decision = validate(bundle)
    print(decision.report())
    return 0 if decision.allowed else 1


if __name__ == "__main__":
    sys.exit(main())
