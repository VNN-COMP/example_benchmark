#!/usr/bin/env python3
"""generate_properties.py -- VNN-COMP example benchmark generator.

Called as:

    python3 generate_properties.py <seed>

Produces, at the repository root:
  - onnx/          the network(s); here the committed nano net f(x) = ReLU(0.5*x)
  - vnnlib/        the generated .vnnlib specifications (VNNLIB 1.0)
  - instances.csv  one row per instance: <onnx_path>,<vnnlib_path>,<timeout>

The single committed network has one input and one output, so each property is tiny
and fast for any verifier to decide -- enough to smoke-test a tool end to end. The seed
makes the input bounds reproducible. VNNLIB 1.0 is emitted on purpose: the platform
converts it to 2.0.
"""
import csv
import os
import random
import sys

ONNX_DIR = "onnx"
VNNLIB_DIR = "vnnlib"
INSTANCES_CSV = "instances.csv"

#: The committed nano network: Y_0 = ReLU(0.5 * X_0), defined for X_0 in [-1, 1].
NETWORK = f"{ONNX_DIR}/test_nano.onnx"
N_INSTANCES = 5
TIMEOUT = 60


def relu(v: float) -> float:
    return max(0.0, v)


def write_vnnlib(path: str, lb: float, ub: float, out_assert: str) -> None:
    """One VNNLIB 1.0 spec: input box X_0 in [lb, ub] plus the output constraint whose
    satisfiability is the verdict (SAT = a point in the box meets it, UNSAT = none does)."""
    with open(path, "w") as f:
        f.write(
            "(declare-const X_0 Real)\n"
            "(declare-const Y_0 Real)\n\n"
            f"(assert (>= X_0 {lb:.6f}))\n"
            f"(assert (<= X_0 {ub:.6f}))\n\n"
            f"{out_assert}\n"
        )


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <seed>")
        sys.exit(1)

    random.seed(int(sys.argv[1]))
    os.makedirs(ONNX_DIR, exist_ok=True)
    os.makedirs(VNNLIB_DIR, exist_ok=True)

    # TODO: replace the example below with your benchmark's own generation. For each
    # instance:
    #   1. write (or reference) a network under onnx/
    #   2. write its specification under vnnlib/
    #   3. append (onnx_path, vnnlib_path, timeout_seconds) to `instances`
    #
    # Everything from here down is only an EXAMPLE: it emits 5 tiny properties against
    # the committed nano network f(x) = ReLU(0.5 * x) so the benchmark runs end to end.
    instances = []
    for i in range(N_INSTANCES):
        # A random input box within the network's [-1, 1] domain. Y = ReLU(0.5 X) is
        # monotonic increasing, so the reachable output over [lb, ub] is [y_lo, y_hi].
        lb, ub = sorted(random.uniform(-1.0, 1.0) for _ in range(2))
        y_lo = relu(0.5 * lb)
        # Alternate clearly-decidable properties so the set exercises both verdicts:
        if i % 2 == 0:
            # Y_0 strictly below the reachable minimum: no witness -> UNSAT (holds).
            out_assert = f"(assert (<= Y_0 {y_lo - 1.0:.6f}))"
        else:
            # Y_0 at the reachable minimum: met by every input -> SAT (violated).
            out_assert = f"(assert (>= Y_0 {y_lo:.6f}))"
        vnnlib_path = f"{VNNLIB_DIR}/prop_{i}.vnnlib"
        write_vnnlib(vnnlib_path, lb, ub, out_assert)
        instances.append((NETWORK, vnnlib_path, TIMEOUT))

    with open(INSTANCES_CSV, "w", newline="") as f:
        writer = csv.writer(f)
        for row in instances:
            writer.writerow(row)


if __name__ == "__main__":
    main()
