# VNN-COMP example benchmark

A tiny, runnable VNN-COMP benchmark you can submit as-is or copy as a starting point.

`generate_properties.py <seed>` emits 5 instances against one committed nano network,
`onnx/test_nano.onnx`, which computes `f(x) = ReLU(0.5 * x)` (one input, one output).
Each instance is a small input box `X_0 ∈ [lb, ub]` with an output constraint on `Y_0`;
half are constructed to be UNSAT (the property holds) and half SAT (a witness exists),
so a run exercises both verdicts. The properties are trivial to decide, which makes this
a fast end-to-end smoke test for a verifier.

Layout:
- `generate_properties.py` — writes `vnnlib/prop_*.vnnlib` (VNNLIB 1.0) and `instances.csv`.
- `onnx/test_nano.onnx` — the committed network (not regenerated).
- `requirements.txt` — empty; the generator is standard-library only.

VNNLIB 1.0 is emitted on purpose — the platform converts it to 2.0.

See the benchmark info page for the full pipeline and requirements:
<https://vnn.repeatability.cps.cit.tum.de/benchmark/info>
