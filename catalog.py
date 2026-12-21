"""Store name, product list and product illustrations."""
from __future__ import annotations

STORE = 'ミライ堂ストア'
PRODUCTS = {1: ('メカニカルキーボード', 1_000_000), 2: ('ワイヤレスマウス', 450_000),
            3: ('モニターアーム', 780_000), 4: ('USBハブ', 320_000)}


def yen(n: int) -> str:
    return f'{n:,} VND'


def art(pid: int) -> str:
    """Inline SVG illustration of product `pid`, hidden from the accessibility tree."""
    shapes = {1: ''.join(f'<rect x="{20 + c * 24}" y="{44 + r * 22}" width="20" height="16" rx="3" fill="#6b7a90"/>'
                         for r in range(3) for c in range(7)),
              2: '<rect x="70" y="28" width="60" height="94" rx="30" fill="#6b7a90"/><rect x="97" y="40" width="6" '
                 'height="22" rx="3" fill="#eef1f6"/>',
              3: '<rect x="30" y="20" width="140" height="60" rx="4" fill="#6b7a90"/><rect x="96" y="80" width="8" '
                 'height="40" fill="#8896ab"/><rect x="66" y="118" width="68" height="8" rx="3" fill="#6b7a90"/>',
              4: '<rect x="30" y="56" width="140" height="44" rx="8" fill="#6b7a90"/>'
                 + ''.join(f'<rect x="{44 + i * 30}" y="70" width="18" height="14" fill="#eef1f6"/>' for i in range(4))}
    return f'<svg aria-hidden="true" viewBox="0 0 200 150" xmlns="http://www.w3.org/2000/svg">{shapes[pid]}</svg>'
