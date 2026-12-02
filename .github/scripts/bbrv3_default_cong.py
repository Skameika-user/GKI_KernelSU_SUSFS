import pathlib, re, sys
p = pathlib.Path('net/ipv4/Kconfig')
s = p.read_text()
if 'default "bbr3" if TCP_CONG_BBR3' in s:
    print('bbr3 default already present'); sys.exit(0)
m = re.search(r'config DEFAULT_TCP_CONG\s*\n[ \t]*string[ \t]*\n', s)
if not m:
    i = s.find('DEFAULT_TCP_CONG')
    sys.exit('string block not found; context:\n' + s[max(0,i-80):i+400])
s = s[:m.end()] + '\tdefault "bbr3" if TCP_CONG_BBR3\n' + s[m.end():]
p.write_text(s)
print('added bbr3 string default')
