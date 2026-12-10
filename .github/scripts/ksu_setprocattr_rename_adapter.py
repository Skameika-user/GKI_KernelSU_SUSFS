#!/usr/bin/env python3
"""ksu_setprocattr_rename_adapter.py — re-anchor Bouteille's
equalise_setprocattr_timing family against the selinux_hide.c the pinned
KernelSU checkout actually ships.

KernelSU-Next (since Dec 2026, incl. the pinned 980cce07) renamed
security_context_to_sid_with_policy() to __security_context_to_sid_with_policy()
and security_context_to_sid_with_policy_rcu() to
__security_context_to_sid_with_policy_rcu(). Bouteille's
equalise_setprocattr_timing_{live,single,susfs}.patch still quote the old
names in both context and payload lines, so every variant rejects on this
fork ("neither applies at fuzz 0 nor is already present") and the
NoMount post-SUSFS step dies.

The fix is mechanical: the renames are pure symbol changes, so rewriting the
old name to the new one in the patch — context and added lines alike —
restores it against the renamed tree, and the probe it inserts is
name-agnostic. This adapter rewrites all three variants of the patch
whenever the old names still appear, after probing the KSU checkout to
confirm the rename actually happened (a fork on the old names is left
untouched). It fails loudly rather than fuzzing if the probe cannot decide.

Usage: ksu_setprocattr_rename_adapter.py <KernelSU-checkout> <bkp-checkout>
The patches under <bkp-checkout>/common/_hook are updated in place.
"""

import os
import sys

RENAMES = [
    ("security_context_to_sid_with_policy_rcu(",
     "__security_context_to_sid_with_policy_rcu("),
    ("security_context_to_sid_with_policy(",
     "__security_context_to_sid_with_policy("),
]

PATCHES = [
    "common/_hook/equalise_setprocattr_timing_live.patch",
    "common/_hook/equalise_setprocattr_timing_single.patch",
    "common/_hook/equalise_setprocattr_timing_susfs.patch",
]


def fail(msg: str) -> None:
    print(f"::error::ksu_setprocattr_rename_adapter: {msg}", file=sys.stderr)
    sys.exit(1)


def read(path: str) -> str:
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError as e:
        fail(f"cannot read {path}: {e}")


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    ksu, bkp = sys.argv[1].rstrip("/"), sys.argv[2].rstrip("/")

    # Probe: does the pinned KSU checkout use the renamed symbols at all?
    probed = False
    for rel in ("kernel/feature/selinux_hide.c",
                "kernel/feature/selinux_hide/selinux_hide_auto.c",
                "kernel/feature/selinux_hide/selinux_hide.c"):
        f = os.path.join(ksu, rel)
        if not os.path.isfile(f):
            continue
        text = read(f)
        # The rename means the __-prefixed definition exists while the
        # bare name survives only as the __-name's prefix.
        if text.count("__security_context_to_sid_with_policy(") > 1:
            probed = True
        elif "security_context_to_sid_with_policy(" in text.replace(
                "__security_context_to_sid_with_policy(", ""):
            # Bare (un-renamed) symbol present: fork predates the rename.
            print("[*] KSU checkout uses the old symbol names; "
                  "patches fit as-is")
            return 0
    if not probed:
        fail(f"no selinux_hide.c with security_context_to_sid_with_policy "
             f"found under {ksu} (tried kernel/feature/selinux_hide.c and "
             f"its subdirectory variants)")

    changed = 0
    for rel in PATCHES:
        path = os.path.join(bkp, rel)
        if not os.path.isfile(path):
            print(f"[*] {rel}: not present, skipped")
            continue
        patch = read(path)
        old = patch
        # Order matters: the _rcu( rename first, or the shorter pattern
        # would corrupt it into ___security_...
        for old_name, new_name in RENAMES:
            patch = patch.replace(old_name, new_name)
        if patch != old:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(patch)
            changed += 1
            print(f"[*] {rel}: re-anchored onto the renamed "
                  f"__security_context_to_sid_with_policy symbols")
    if not changed:
        print("[*] no patch needed a rename; already adapted?")
    return 0


if __name__ == "__main__":
    sys.exit(main())
