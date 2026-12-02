import os, re, sys, pathlib
src = pathlib.Path('net/ipv4/sysctl_net_ipv4.c')
text = src.read_text()
if 'tcp_plb_net_id' in text:
    print('PLB already present; nothing to do'); sys.exit(0)
kp = os.environ.get('KP', '')
base = '0001-net-tcp-backport-BBRv3-to-android14-6.1'
patch = next((p for p in (f'{kp}/{base}-lts.patch', f'{kp}/{base}.patch')
              if pathlib.Path(p).exists()), None)
if not patch: sys.exit('BBRv3 patch file not found')
pt = pathlib.Path(patch).read_text()
sec = re.search(r'diff --git a/net/ipv4/sysctl_net_ipv4\.c.*?(?=\ndiff --git |\Z)', pt, re.S).group(0)
target = next(('@@ ' + h for h in re.split(r'(?m)^@@ ', sec) if h.startswith('-41,')), None)
if not target: sys.exit('sysctl hunk #2 not found in patch')
added = [l[1:] for l in target.splitlines() if l.startswith('+')]
vars_lines, plb_lines = added[:2], added[2:]
for anchor, block in (('/* obsolete */', vars_lines),
                      ('/* Update system visible IP port range */', plb_lines)):
    i = text.find(anchor)
    if i == -1: sys.exit(f'anchor missing: {anchor}')
    ls = text.rfind('\n', 0, i) + 1
    text = text[:ls] + '\n'.join(block) + '\n' + text[ls:]
src.write_text(text)
print('BBRv3 PLB fixup applied')
