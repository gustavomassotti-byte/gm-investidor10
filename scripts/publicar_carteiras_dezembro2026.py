#!/usr/bin/env python3
"""Baixa e valida exclusivamente as cinco carteiras mensais GM aprovadas para dezembro 2026."""
from pathlib import Path
from hashlib import sha256
from urllib.request import Request, urlopen
from time import sleep

DOCUMENTOS = [["GM_Research_Carteira_Dividendos_Dezembro2026_FINAL.pdf","https://gumassotti-bxkus.wordpress.com/wp-content/uploads/2026/12/gm_research_carteira_dividendos_dezembro2026_final.pdf","2f9f6ab63deaae6663c8fc47f1263841240096bd5f5097cfc2b36d2974b12f2f"],["GM_Research_Carteira_FIIs_Dezembro2026_FINAL.pdf","https://gumassotti-bxkus.wordpress.com/wp-content/uploads/2026/12/gm_research_carteira_fiis_dezembro2026_final.pdf","1c1d854a673c64a707a34518f436931d3f80eb3c3e638c8a8036330e6c02990c"],["GM_Research_Carteira_BuyHold_Dezembro2026_FINAL.pdf","https://gumassotti-bxkus.wordpress.com/wp-content/uploads/2026/12/gm_research_carteira_buyhold_dezembro2026_final.pdf","496203b51975f0db991ab8dd1f40ce9cc768b4136e4d3354aa693ecac510ffe1"],["GM_Research_Carteira_BDRs_Dezembro2026_FINAL.pdf","https://gumassotti-bxkus.wordpress.com/wp-content/uploads/2026/12/gm_research_carteira_bdrs_dezembro2026_final.pdf","207f6c7f74e9c1432368159ed90c9f8514ec72778132d04b632d2818be48503e"],["GM_Research_Carteira_SmallCaps_Dezembro2026_FINAL.pdf","https://gumassotti-bxkus.wordpress.com/wp-content/uploads/2026/12/gm_research_carteira_smallcaps_dezembro2026_final.pdf","dab75d9f6759adfa837f9ff03ee98c0d122bf8e138a9aca487a81a090c8059ea"]]
DESTINO = Path('documentos/carteiras')

def main():
    for filename, url, expected in DOCUMENTOS:
        dest = DESTINO / filename
        if dest.exists():
            if sha256(dest.read_bytes()).hexdigest() != expected:
                raise RuntimeError(f'Arquivo já existe e possui conteúdo diferente: {dest}')
            print('Preservado:', dest)
            continue
        for attempt in range(3):
            try:
                req = Request(url, headers={'User-Agent':'Mozilla/5.0 GM-Research-Publisher/2026'})
                with urlopen(req, timeout=90) as response:
                    data = response.read(15_000_001)
                if len(data) > 15_000_000 or not data.startswith(b'%PDF-'):
                    raise RuntimeError(f'Arquivo não é PDF ou excede limite: {filename}')
                if sha256(data).hexdigest() != expected:
                    raise RuntimeError(f'SHA256 divergente: {filename}')
                break
            except Exception:
                if attempt == 2: raise
                sleep(3)
        DESTINO.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix('.pdf.pending')
        tmp.write_bytes(data)
        tmp.rename(dest)
        print('Publicado:', dest, len(data), 'bytes')
    print('Cinco carteiras de dezembro validadas.')

if __name__ == '__main__': main()
