#!/usr/bin/env python3
"""susfs_lts_context_adapter.py — reconcile the SUSFS 50_add hunks with the
tree that android14-6.1-lts (plus the NoMount stack applied before SUSFS)
actually ships. Four hunks reject; none is a semantic conflict, all are
context drift. Guard payloads stay byte-identical; only context lines are
rewritten (with @@ counts updated). The tree is probed first: a tree without
the drift is left alone. show_smaps_rollup()'s hunk is dropped from the patch
and its sus_map guard placed into the tree by anchor (the approach Bouteille's
own apply_susfs_kernel.sh uses). Fails loudly when an anchor is not found.
Usage: susfs_lts_context_adapter.py <susfs4ksu-checkout> <kernel-tree>
"""
import re
import sys

NS_OLD = " \tmnt->mnt.mnt_flags &= ~(MNT_WRITE_HOLD|MNT_MARKED|MNT_INTERNAL);\n"
NS_NEW = " \tmnt->mnt.mnt_flags &= ~(MNT_WRITE_HOLD|MNT_MARKED|MNT_INTERNAL|MNT_UMOUNT);\n"
STAT_OLD = (" \t\t\t\t  STATX_ATTR_DAX);\n \n \tmnt_userns = mnt_user_ns(path->mnt);\n")
STAT_NEW = (" \t\t\t\t  STATX_ATTR_DAX |\n \t\t\t\t  STATX_ATTR_VERITY);\n \n"
            " \tmnt_userns = mnt_user_ns(path->mnt);\n")
TM3_OLD = (" \t\tdev = inode->i_sb->s_dev;\n \t\tino = inode->i_ino;\n"
           " \t\tpgoff = ((loff_t)vma->vm_pgoff) << PAGE_SHIFT;\n")
NM_OLD = (" \tint error = path_lookupat(nd, flags, &path);\n \tif (!error) {\n"
          "+#ifdef CONFIG_KSU_SUSFS_OPEN_REDIRECT\n")
ROLLOUP_OLD = ("\tdo {\n\t\textern bool pathhide_match_file(struct file *f);\n\n"
               "\t\tif (vma->vm_file && pathhide_match_file(vma->vm_file))\n"
               "\t\t\tcontinue;\n\t\tsmap_gather_stats(vma, &mss, 0);\n"
               "\t\tlast_vma_end = vma->vm_end;\n")
ROLLOUP_NEW = ("\tdo {\n\t\textern bool pathhide_match_file(struct file *f);\n\n"
               "\t\tif (vma->vm_file && pathhide_match_file(vma->vm_file))\n"
               "\t\t\tcontinue;\n#ifdef CONFIG_KSU_SUSFS_SUS_MAP\n"
               "\t\tif (vma->vm_file && SUSFS_IS_INODE_SUS_MAP(file_inode(vma->vm_file)))\n"
               "\t\t\tgoto bypass_orig_flow;\n"
               "#endif // #ifdef CONFIG_KSU_SUSFS_SUS_MAP\n"
               "\t\tsmap_gather_stats(vma, &mss, 0);\n"
               "#ifdef CONFIG_KSU_SUSFS_SUS_MAP\nbypass_orig_flow:\n"
               "#endif // #ifdef CONFIG_KSU_SUSFS_SUS_MAP\n"
               "\t\tlast_vma_end = vma->vm_end;\n")


def fail(msg):
    print(f"::error::susfs_lts_context_adapter: {msg}", file=sys.stderr)
    sys.exit(1)


def read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError as e:
        fail(f"cannot read {path}: {e}")


def write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def fix_header(patch, header, added):
    i = patch.find(header)
    if i < 0:
        fail(f"hunk header {header!r} not found in the patch")
    j = patch.index("\n", i)
    line = patch[i:j]
    m = re.match(r"@@ -(\d+),(\d+) \+(\d+),(\d+) @@(.*)", line)
    if not m:
        fail(f"unparsable hunk header: {line!r}")
    a, b, c, d = (int(g) for g in m.groups()[:4])
    if added == 0:
        return patch
    new = f"@@ -{a},{b + added} +{c},{d + added} @@{m.group(5)}"
    return patch[:i] + new + patch[j:]


def build_nm_new(tree):
    text = read(tree + "/fs/namei.c")
    m = re.search(r"\textern bool ghost_hidden_path\(const struct path \*gp\);\n\n"
                  r"\tif \(!error\) \{\n\t\tif \(ghost_hidden_path\(&path\)\) \{\n"
                  r"\t\t\tpath_put\(&path\);\n\t\t\treturn -ENOENT;\n\t\t\}\n", text)
    if not m:
        return None
    ctx = "".join(" " + l + "\n" for l in m.group(0).split("\n")[:-1])
    return " \tint error = path_lookupat(nd, flags, &path);\n" + ctx + \
        "+#ifdef CONFIG_KSU_SUSFS_OPEN_REDIRECT\n"


def build_tm3_new(tree):
    text = read(tree + "/fs/proc/task_mmu.c")
    m = re.search(r"(#ifdef CONFIG_NOMOUNT\n\t\t\{ extern void vfs_map_meta_override"
                  r"\(const struct inode \*,.*?\n#endif\n)", text, re.S)
    if not m:
        return None
    ctx = "".join(" " + l + "\n" for l in m.group(1).split("\n")[:-1])
    return " \t\tdev = inode->i_sb->s_dev;\n \t\tino = inode->i_ino;\n" + ctx + \
        " \t\tpgoff = ((loff_t)vma->vm_pgoff) << PAGE_SHIFT;\n"


def drop_rollup_hunk(patch):
    for m in re.finditer(r"@@ -\d+,\d+ \+\d+,\d+ @@[^\n]*show_smaps_rollup[^\n]*\n", patch):
        start = m.start()
        end = patch.find("\n@@ ", m.end())
        end = len(patch) if end < 0 else end
        if "goto bypass_orig_flow;" in patch[start:end]:
            return patch[:start] + patch[end + 1:]
    fail("rollup hunk: no show_smaps_rollup() hunk with the sus_map guard "
         "found in the patch -- susfs changed shape")


def main():
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    susfs_dir, tree = sys.argv[1], sys.argv[2]
    patch_path = (susfs_dir.rstrip("/") +
                  "/kernel_patches/50_add_susfs_in_gki-android14-6.1.patch")
    patch = read(patch_path)
    notes = []

    if "MNT_WRITE_HOLD|MNT_MARKED|MNT_INTERNAL|MNT_UMOUNT" in read(tree + "/fs/namespace.c"):
        if patch.count(NS_OLD) == 1:
            patch = patch.replace(NS_OLD, NS_NEW, 1)
            notes.append("namespace.c: clone_mnt context updated (MNT_UMOUNT)")
        elif NS_NEW not in patch:
            fail("namespace.c: expected exactly one clone_mnt context line")

    if "STATX_ATTR_VERITY" in read(tree + "/fs/stat.c"):
        if patch.count(STAT_OLD) == 1:
            patch = patch.replace(STAT_OLD, STAT_NEW, 1)
            patch = fix_header(patch, "@@ -120,10 +135,51", 1)
            notes.append("stat.c: vfs_getattr_nosec context updated (VERITY)")
        elif STAT_NEW not in patch:
            fail("stat.c: expected exactly one STATX_ATTR_DAX tail")

    if "ghost_hidden_path" in read(tree + "/fs/namei.c"):
        new = build_nm_new(tree)
        if new is None:
            fail("namei.c: ghost_hidden_path present but the guard block "
                 "could not be read from the tree")
        if new not in patch:
            if patch.count(NM_OLD) != 1:
                fail("namei.c: expected exactly one do_o_path context run")
            added = new.count("\n") - NM_OLD.count("\n")
            patch = patch.replace(NM_OLD, new, 1)
            patch = fix_header(patch, "@@ -3752,24 +3905,61", added)
            notes.append("namei.c: do_o_path context updated (ghost guard)")

    if "vfs_map_meta_override" in read(tree + "/fs/proc/task_mmu.c"):
        new = build_tm3_new(tree)
        if new is None:
            fail("task_mmu.c: vfs_map_meta_override present but the "
                 "CONFIG_NOMOUNT block could not be read from the tree")
        if new not in patch:
            if patch.count(TM3_OLD) != 1:
                fail("task_mmu.c: expected exactly one dev/ino/pgoff run")
            added = new.count("\n") - TM3_OLD.count("\n")
            patch = patch.replace(TM3_OLD, new, 1)
            patch = fix_header(patch, "@@ -288,9 +299,36", added)
            notes.append(f"task_mmu.c: show_map_vma context updated (+{added})")

    if "pathhide_match_file" in read(tree + "/fs/proc/task_mmu.c"):
        tm_path = tree + "/fs/proc/task_mmu.c"
        tm = read(tm_path)
        if ROLLOUP_NEW in tm:
            notes.append("task_mmu.c: rollup guard already present")
        elif tm.count(ROLLOUP_OLD) == 1:
            patch = drop_rollup_hunk(patch)
            write(tm_path, tm.replace(ROLLOUP_OLD, ROLLOUP_NEW, 1))
            notes.append("task_mmu.c: show_smaps_rollup sus_map guard placed "
                         "by anchor (hunk dropped from the patch)")
        else:
            fail("task_mmu.c: pathhide present but the rollup loop anchor "
                 "was not found exactly once")

    write(patch_path, patch)
    for n in notes:
        print(f"[*] {n}")
    if not notes:
        print("[*] no context drift found; patch untouched")
    return 0


if __name__ == "__main__":
    sys.exit(main())
