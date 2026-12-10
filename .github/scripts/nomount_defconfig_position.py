#!/usr/bin/env python3
"""nomount_defconfig_position.py — keep CONFIG_NOMOUNT=y out of the defconfig
the Kleaf `check_defconfig="minimized"` step diffs against.

Bouteille's apply_nomount_stack.sh `hookless` step appends CONFIG_NOMOUNT=y to
the tail of arch/arm64/configs/gki_defconfig (bkp sed -i + echo). The Kleaf
build then runs `make savedefconfig` and diffs the result against that same
defconfig. savedefconfig re-emits symbols in Kconfig declaration order, so the
appended line appears at the wrong position -- CONFIG_NOMOUNT lands among the
fs/ symbols, not at the tail -- and the diff fails the build:

    ERROR: savedefconfig does not match common/arch/arm64/configs/gki_defconfig
    -CONFIG_NOMOUNT=y

(On this tree the appended line is not even re-emitted at the tail, so the
diff shows it as removed outright.)

The fix: after the whole NoMount stack has been applied and verified (the
script's own verify_hookless hard-fails unless CONFIG_NOMOUNT=y is in the
defconfig, so the line must exist while the stack runs), move the line out of
the defconfig and into the wild_defconfig.fragment the build already applies
via --defconfig_fragment. The fragment is applied after the minimized check,
so the kernel still gets CONFIG_NOMOUNT=y (fs/nomount.o is built, every hook
is compiled in) while the defconfig stays byte-identical to what
`make defconfig && make savedefconfig` produces from it.

This is verified locally on the android14-6.1-lts tree (6.1.194,
56ad3316d): a defconfig with the line removed produces a clean NOMOUNT-free
diff, and the symbol still resolves from the fragment (NOMOUNT is a plain
bool with `default n`, no dependencies).

Usage: nomount_defconfig_position.py <common-kernel-folder> <fragment>

Exits non-zero if the defconfig does not carry CONFIG_NOMOUNT=y (the stack
that must have written it did not run) or if the line cannot be removed.
"""

import os
import sys


def fail(msg: str) -> None:
    print(f"::error::nomount_defconfig_position: {msg}", file=sys.stderr)
    sys.exit(1)


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    common, fragment = sys.argv[1].rstrip("/"), sys.argv[2]

    defconfig = os.path.join(common, "arch/arm64/configs/gki_defconfig")
    if not os.path.isfile(defconfig):
        fail(f"no gki_defconfig at {defconfig}")

    with open(defconfig, encoding="utf-8") as fh:
        lines = fh.read().splitlines(keepends=True)

    kept = [l for l in lines if l.strip() != "CONFIG_NOMOUNT=y"]
    if len(kept) == len(lines):
        # Nothing to move. Either an older stack that never wrote the line,
        # or this adapter already ran. Not an error: the state we want is
        # "line absent from defconfig"; report and leave the fragment alone
        # unless it is missing the symbol.
        print("[*] gki_defconfig: no CONFIG_NOMOUNT=y line; nothing to move")
        if os.path.isfile(fragment):
            with open(fragment, encoding="utf-8") as fh:
                if "CONFIG_NOMOUNT=y" in fh.read():
                    print("[*] fragment already carries CONFIG_NOMOUNT=y")
                    return 0
        fail(f"CONFIG_NOMOUNT=y is in neither {defconfig} nor the fragment; "
             f"the NoMount stack did not run")
    removed = len(lines) - len(kept)

    # Fragment path may live outside the kernel tree (wild_defconfig.fragment
    # is created by initialize-config-fragment before any step appends).
    frag_dir = os.path.dirname(fragment)
    if frag_dir:
        os.makedirs(frag_dir, exist_ok=True)

    have_symbol = False
    frag = ""
    if os.path.isfile(fragment):
        with open(fragment, encoding="utf-8") as fh:
            frag = fh.read()
        have_symbol = any(l.strip() == "CONFIG_NOMOUNT=y" for l in frag.splitlines())

    if not have_symbol:
        # Label comments match append_fragment.py's output style so the
        # fragment's contents stay traceable to the step that wrote them.
        entry = (
            "\n# CONFIG_NOMOUNT: moved from gki_defconfig (nomount_defconfig_position)\n"
            "CONFIG_NOMOUNT=y\n"
        )
        with open(fragment, "a", encoding="utf-8") as fh:
            if frag_dir and frag and not frag.endswith("\n"):
                fh.write("\n")
            fh.write(entry)
    else:
        print("[*] fragment already carries CONFIG_NOMOUNT=y; only removing the defconfig line")

    with open(defconfig, "w", encoding="utf-8") as fh:
        fh.write("".join(kept))

    print(f"[*] gki_defconfig: removed {removed} CONFIG_NOMOUNT=y line(s); "
          f"CONFIG_NOMOUNT=y now applied via {os.path.basename(fragment)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
