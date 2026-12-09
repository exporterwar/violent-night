# VIOLENT NIGHT Math Engine

Initial executable math-engine layer for the 7×7 Cluster Pays game.

## Implemented
- Immutable rectangular grid model and position/cluster value objects.
- Deterministic connected-component detection.
- Configurable minimum cluster size and adjacency offsets.
- Standard-library unit tests.

## Run tests

```bash
python -m unittest discover -s tests -v
```

The algorithm is implemented; its parameters are supplied by game configuration. Paytable, symbol distribution, wild behavior, cascades, bonus logic, RTP tuning and outcome-book generation are separate layers and are not yet implemented.
