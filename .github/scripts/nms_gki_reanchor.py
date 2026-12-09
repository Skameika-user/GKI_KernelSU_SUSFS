import re, sys, pathlib
p = pathlib.Path('bouton_kernel_patches/common/_ghost/ghost_statx_6_1.patch')
s = p.read_text()
# идемпотентность: уже переякорен в прошлом прогоне
if '@@ -654,6 +657,9 @@' in s:
    print('ghost_statx: already re-anchored'); sys.exit(0)
# Правильный ханк для текущего GKI 6.1 LTS: ghost_statx() возвращает 0 БЕЗ
# putname() -- filename здесь владеет вызывающий (do_statx / vfs_fstatat).
NEW = (
"@@ -654,6 +657,9 @@ int vfs_statx(int dfd, struct filename *name, int flags,\n"
" \tif (unlikely((flags & AT_EMPTY_PATH) && vfs_emptyname(name)))\n"
" \t\treturn -ENOENT;\n"
" \n"
"+\tif (ghost_statx(dfd, name, flags, stat, request_mask))\n"
"+\t\treturn 0;\n"
"+\n"
" \t/*\n"
" \t * Work around 32 bit ASM register limit in do_sys_name_to_handle,\n"
" \t * so we don't need to allocate the f_handle on-stack for the lookup\n"
)
pat = re.compile(r"@@ -662,6 \+668,14 @@ int vfs_statx\(.*\Z", re.S)
if not pat.search(s):
    sys.exit('ghost_statx: vfs_statx hunk anchor not found - upstream patch layout changed')
p.write_text(pat.sub(NEW, s))
print('ghost_statx: re-anchored vfs_statx hunk for GKI 6.1 LTS (caller owns filename, no putname)')
