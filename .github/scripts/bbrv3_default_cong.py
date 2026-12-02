import pathlib, sys
p = pathlib.Path('net/ipv4/Kconfig')
s = p.read_text()
if 'config DEFAULT_TCP_CONG_BBR3' in s:
    print('BBR3 choice already present'); sys.exit(0)
if 'config DEFAULT_TCP_CONG_CUBIC' not in s:
    sys.exit('CUBIC choice anchor missing')
s = s.replace('config DEFAULT_TCP_CONG_CUBIC',
    'config DEFAULT_TCP_CONG_BBR3\n\tbool "BBR3" if TCP_CONG_BBR3=y\n\nconfig DEFAULT_TCP_CONG_CUBIC', 1)
s = s.replace('default "cubic" if DEFAULT_TCP_CONG_CUBIC',
    'default "bbr3" if DEFAULT_TCP_CONG_BBR3\n\tdefault "cubic" if DEFAULT_TCP_CONG_CUBIC', 1)
p.write_text(s)
print('added BBR3 default choice')
