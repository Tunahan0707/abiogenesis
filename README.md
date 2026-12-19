# Digital Abiogenesis

A small Python artificial-chemistry sandbox for exploring whether simple molecular interaction rules can produce catalytic organization. This is an educational toy model, **not** a scientifically validated account of the origin of life.

## v0.1 model

- Molecules are binary strings; the initial pool contains only single-bit monomers (0 and 1).
- The environment continuously feeds monomers into the system (open matter system).
- Molecules can decay.
- Two molecules can ligate: A + B -> AB.
- Ligation occurs spontaneously at a low baseline probability.
- A molecule can catalyse ligation when its complete sequence occurs in the proposed product. The catalyst remains in the pool and is not consumed.
- Reactions consume energy; energy is replenished at a fixed rate.
- There is no hard-coded replicator, copy operation, replication motif, fitness score, or mutation mechanism.

The catalytic rule is deliberately simple and artificial. It lets us test whether catalytic interactions can arise under a uniform rule, but it does not establish that real prebiotic chemistry behaves this way. This version does not yet include cleavage, spatial structure, molecular folding, realistic reaction kinetics, or empirically grounded chemistry.

## Run

Python 3.10+; no third-party dependencies.

```bash
python run_simulation.py
```

The run writes results.csv in the working directory.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Next scientific questions

1. Does the system form persistent catalytic relationships, or are catalytic events isolated?
2. Do reaction networks become autocatalytic, rather than merely containing one-off catalysts?
3. How sensitive are outcomes to feed rate, decay, energy supply, and chain-length limits?
4. Can a copying-like process emerge from reaction networks without adding a copy rule?

Results should be evaluated across many random seeds, not a single run.
