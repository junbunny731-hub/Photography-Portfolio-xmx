from pathlib import Path
from urllib.request import urlopen

folder=Path(__file__).resolve().parents[1]/'photos/fonts'
for family,path in [('Inter','inter'),('NotoSansSC','notosanssc')]:
    with urlopen(f'https://raw.githubusercontent.com/google/fonts/main/ofl/{path}/OFL.txt',timeout=30) as response:
        data=response.read()
    assert b'SIL OPEN FONT LICENSE' in data
    (folder/f'OFL-{family}.txt').write_bytes(data)
    print(f'Saved OFL-{family}.txt',flush=True)
