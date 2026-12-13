# Mirror of the cross-case multimetagraph

This directory is a copy of `docs/multimetagraph/` in cogpy/ad-res-j7, where it is built by
`scripts/build_multimetagraph.py`. Do not edit it here: change the canonical copy, rebuild it
there, then refresh this copy with

    python3 -I scripts/sync_multimetagraph.py --from /path/to/ad-res-j7

`MIRROR.json` records the canonical commit this copy was taken from. Verify the copy with
`python3 -I scripts/sync_multimetagraph.py --check`.

Nothing in the graph is a finding that any person committed an offence; read `README.md`
before relying on it.
