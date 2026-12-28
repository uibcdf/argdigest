"""Measure warm calls in a fresh interpreter, with no timing assertions."""

from __future__ import annotations

import argparse
from statistics import median
from time import thread_time
from timeit import Timer

import argdigest
from argdigest import arg_digest, argument_digest


def core_cases():
    def plain(value, skip_digestion=False):
        return value

    @argument_digest("amount")
    def convert(amount):
        return int(amount)

    @arg_digest(digestion_style="decorator", strictness="error")
    def digest(amount):
        return amount

    normal = arg_digest(argument_digestion=False)(plain)
    mapped = arg_digest.map(
        argument_digestion=False, value={"kind": "std", "rules": ["strip"]}
    )(plain)

    @arg_digest(argument_digestion=False)
    def options(path, /, *items, **opts):
        return path, items, opts

    assert digest("7") == 7 and mapped(" text ") == "text"
    assert mapped(" text ", True) == mapped(" text ", skip_digestion=True) == " text "
    return locals(), [
        "plain(7)",
        "normal(7)",
        "normal(value=7)",
        "normal(7,skip_digestion=True)",
        "normal(7,True)",
        "digest('7')",
        "mapped(' text ')",
        "mapped(' text ',skip_digestion=True)",
        "mapped(' text ',True)",
        "options('file',1,2,tag=3)",
    ]


def molsysmt_cases():
    import molsysmt as msm
    from molsysmt.native import MolSys

    print("MolSysMT", msm.__file__)
    mol = MolSys(n_atoms=3)
    for skip in (False, True):
        assert msm.get(mol, n_atoms=True, skip_digestion=skip) == 3
        assert msm.has_attribute(mol, "n_atoms", skip_digestion=skip)
    return locals(), [
        "msm.get(mol,n_atoms=True)",
        "msm.has_attribute(mol,'n_atoms')",
        "msm.get(mol,n_atoms=True,skip_digestion=True)",
        "msm.has_attribute(mol,'n_atoms',skip_digestion=True)",
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--molsysmt", action="store_true", help="run client calls only")
    args = parser.parse_args()
    print("ArgDigest", argdigest.__file__)
    namespace, cases = molsysmt_cases() if args.molsysmt else core_cases()
    warmup, loops = (10, 220) if args.molsysmt else (100, 2400)
    timers = {s: Timer(s, globals=namespace, timer=thread_time) for s in cases}
    samples = {s: [] for s in cases}
    for timer in timers.values():
        timer.timeit(warmup)
    for trial in range(7):
        offset = trial % len(cases)
        for name in cases[offset:] + cases[:offset]:
            samples[name].append(timers[name].timeit(loops) * 1e6 / loops)
    for name, values in samples.items():
        print(name, f"{median(values):.3f}", "us", ",".join(f"{v:.3f}" for v in values))


if __name__ == "__main__":
    main()
