#!/usr/bin/env python3
"""Re-anchor ghost_statx_6_1.patch for trees newer than the pinned 6.1 shape.

The upstream patch targets the 6.1/6.6 release shape of vfs_statx():

    error = filename_lookup(...);
    if (error)
            goto out;

    error = vfs_getattr(&path, stat, request_mask, flags);

The android14-6.1-lts branch carries a newer vfs_statx() that added an error
path after vfs_getattr():

    error = vfs_getattr(&path, stat, request_mask, flags);
    if (error)
            goto out_path;

When fs/stat.c in the kernel tree has that `if (error) goto out_path;` pair
inside vfs_statx(), the 6.1 patch's second hunk fails (apply_nomount_stack.sh
dies at fuzz 0, by design -- no silent fuzz). This script probes the tree and
rewrites ONLY the context of the second hunk (the trailing context lines after
the inserted guard), preserving the guard itself byte-for-byte.

Usage:
    python3 nomount_statx_lts_adapter.py <kernel_patches_folder> <kernel_tree>

Exits 0 with "already fits" when the pristine patch applies to this tree,
exits 0 with "re-anchored" after a successful rewrite, exits 1 on mismatch.
"""
import os
import re
import subprocess
import sys


def patch_fits(patch_path: str, tree: str) -> bool:
    """True when `patch` dry-runs cleanly at fuzz 0 on the tree."""
    r = subprocess.run(
        ["patch", "-p1", "-F0", "--forward", "--dry-run", "-d", tree],
        stdin=open(patch_path, "r"),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return r.returncode == 0


def main() -> int:
    if len(sys.argv) != 3:
        print(
            "usage: nomount_statx_lts_adapter.py <kernel_patches_folder> <kernel_tree>",
            file=sys.stderr,
        )
        return 1
    kpf, tree = sys.argv[1], sys.argv[2]
    p = os.path.join(kpf, "common", "_ghost", "ghost_statx_6_1.patch")
    if not os.path.isfile(p):
        print(f"ghost_statx: {p} not found", file=sys.stderr)
        return 1

    # Idempotence first: the pristine patch already fits this tree -> done.
    if patch_fits(p, tree):
        print("ghost_statx: pristine 6.1 variant already fits this tree")
        return 0

    s = open(p).read()

    # Second idempotence case: a previous run of this adapter already rewrote
    # the patch (the tree has the guard applied, so patch_fits is false for
    # both directions of "fits"). Recognise our own output verbatim.
    if "@@ -229,8 +230,13 @@" in s and " \tif (error)\n \t\tgoto out_path;\n" in s:
        print("ghost_statx: adapter output already in place for this tree")
        return 0

    # The guard insertion is anchored after the lookup's `goto out;`. That
    # part is identical on every shape. What moves is the trailing context:
    # newer trees insert `if (error) goto out_path;` right after the
    # vfs_getattr() call line that the hunk carries as trailing context.
    stat_c = os.path.join(tree, "fs", "stat.c")
    if not os.path.isfile(stat_c):
        print("ghost_statx: fs/stat.c not found in the tree", file=sys.stderr)
        return 1
    t = open(stat_c).read()
    if "goto out_path" not in t.split("static int vfs_statx", 1)[1].split("\nstatic", 1)[0]:
        # Tree is neither the 6.1 release shape (patch would have fit) nor the
        # newer shape we know how to rewrite. Refuse rather than guess.
        print(
            "ghost_statx: vfs_statx() in this tree matches no known shape; "
            "refusing to re-anchor blindly",
            file=sys.stderr,
        )
        return 1

    old_tail = (
        "+\tif (ghost_hidden_path(&path)) {\n"
        "+\t\tpath_put(&path);\n"
        "+\t\terror = -ENOENT;\n"
        "+\t\tgoto out;\n"
        "+\t}\n"
        " \n"
        " \terror = vfs_getattr(&path, stat, request_mask, flags);\n"
        " \n"
    )
    # On the lts shape the tree itself carries the error pair after
    # vfs_getattr(), so those two lines become CONTEXT (leading space), not
    # additions -- the guard itself stays byte-identical.
    new_tail = (
        "+\tif (ghost_hidden_path(&path)) {\n"
        "+\t\tpath_put(&path);\n"
        "+\t\terror = -ENOENT;\n"
        "+\t\tgoto out;\n"
        "+\t}\n"
        " \n"
        " \terror = vfs_getattr(&path, stat, request_mask, flags);\n"
        " \tif (error)\n"
        " \t\tgoto out_path;\n"
        " \n"
    )
    # First occurrence is inside the vfs_statx() hunk (hunk 2 of the patch).
    if s.count(old_tail) != 1:
        print(
            f"ghost_statx: expected the known 6.1 hunk tail exactly once, "
            f"found {s.count(old_tail)}; upstream patch layout changed",
            file=sys.stderr,
        )
        return 1
    s = s.replace(old_tail, new_tail, 1)
    # The hunk header must count what the rewrite produced. Context-only
    # rewrite: the old-file side gains the two `if (error)/goto out_path;`
    # context lines too, so @@ -229,6 +230,11 @@ (5 old + 5 new context
    # lines + 5 added... recompute both sides from the actual hunk instead
    # of hardcoding: +11 stays +11 on the new side (same added lines), the
    # old side grows by 2 -> -229,8.
    s2 = re.sub(
        r"@@ -229,6 \+230,11 @@",
        "@@ -229,8 +230,13 @@",
        s,
        count=1,
    )
    if s2 == s:
        print(
            "ghost_statx: hunk header @@ -229,6 +230,11 @@ not found; "
            "upstream patch layout changed",
            file=sys.stderr,
        )
        return 1
    s = s2

    open(p, "w").write(s)

    if not patch_fits(p, tree):
        print(
            "ghost_statx: re-anchored patch still does not fit; "
            "restore the pristine patch and re-anchor manually",
            file=sys.stderr,
        )
        return 1

    print("ghost_statx: re-anchored for the android14-6.1-lts vfs_statx() shape")
    return 0


if __name__ == "__main__":
    sys.exit(main())
