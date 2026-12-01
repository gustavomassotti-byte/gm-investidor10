#!/usr/bin/env python3
"""Importação pontual de oito PDFs GM aprovados em 30/11/2026; verifica SHA256 e não altera arquivos existentes."""
from pathlib import Path
from hashlib import sha256
from urllib.request import Request, urlopen
from time import sleep

DOCUMENTOS = [["documentos/renda-fixa/GM_Research_O_Futuro_do_CDI_Novembro_2026.pdf","https://gumassotti-bxkus.wordpress.com/wp-content/uploads/2026/11/gm_research_o_futuro_do_cdi_novembro_2026.pdf","d561578afcc94e6df3d51d39c729a0ad2a6c9ee767fa12fc39d449aa7e1133b9"],["documentos/editorial/GM_Corporate_Quanto_da_sua_margem_voce_realmente_controla_27Nov2026.pdf","https://gumassotti-bxkus.wordpress.com/wp-content/uploads/2026/11/gm_corporate_quanto_da_sua_margem_voce_realmente_controla_27nov2026.pdf","971ce79905a198b59a36284f0888c3680d06b76d6c0b91f946686f15eddf2dce"],["documentos/editorial/GM_Cambio_e_Fluxos_01_Quem_Move_o_Dolar_2026-11-27.pdf","https://gumassotti-bxkus.wordpress.com/wp-content/uploads/2026/11/gm_cambio_e_fluxos_01_quem_move_o_dolar_2026-11-27.pdf","05e27b4437797ac61f59858cf47086da91cbc4e8cd0e8ef5afaa1eda72bc4c5c"],["documentos/editorial/GM_Cambio_e_Fluxos_Apresentacao_da_Serie_2026-11-28.pdf","https://gumassotti-bxkus.wordpress.com/wp-content/uploads/2026/11/gm_cambio_e_fluxos_apresentacao_da_serie_2026-11-28.pdf","60739f27a0cb500b79407071333a9e820ed6fddce687d93988081f8013a2458e"],["documentos/editorial/GM_Research_A_Proxima_Lideranca_Rotacao_Setorial_2026-11-21.pdf","https://gumassotti-bxkus.wordpress.com/wp-content/uploads/2026/11/gm_research_a_proxima_lideranca_rotacao_setorial_2026-11-21.pdf","9a4242967304fe81dc3fbab509f88b2be2f1958a6941d9b4547d1f3b20f4b19d"],["documentos/editorial/GM_Research_A_Vida_Muda_A_Carteira_Tambem_2026-11-21.pdf","https://gumassotti-bxkus.wordpress.com/wp-content/uploads/2026/11/gm_research_a_vida_muda_a_carteira_tambem_2026-11-21.pdf","14e4943323f98a4ae4b13f0fe67cdb0dd9d1b8e51e43763bdc37a2dd59c0f832"],["documentos/editorial/O_Dolar_Esta_Caro.pdf","https://gumassotti-bxkus.wordpress.com/wp-content/uploads/2026/11/o_dolar_esta_caro.pdf","6c9ebbb4241f80b9d59ab758d3c61fee8d78caab5bf385deee317389ef477be6"],["documentos/editorial/GM_Research_Dolar_Diesel_Margem_Transportadoras_Tijucas_Nov2026.pdf","https://gumassotti-bxkus.wordpress.com/wp-content/uploads/2026/11/gm_research_dolar_diesel_margem_transportadoras_tijucas_nov2026.pdf","e624bbf60858e57cb6630705427673be2511bf2d735fb2e5bc67c721e53f8760"]]

def main():
    for relative, url, expected_sha in DOCUMENTOS:
        dest = Path(relative)
        if dest.exists():
            actual = sha256(dest.read_bytes()).hexdigest()
            if actual != expected_sha:
                raise RuntimeError(f'Arquivo já existe com SHA diferente; não substituir: {relative}')
            print('Já preservado:', relative)
            continue
        data = None
        for attempt in range(3):
            try:
                req = Request(url, headers={'User-Agent':'Mozilla/5.0 GM-Research-Archiver/1.0'})
                with urlopen(req, timeout=100) as response:
                    data = response.read(25_000_001)
                if len(data) > 25_000_000 or not data.startswith(b'%PDF-'):
                    raise RuntimeError('PDF inválido ou acima de 25 MB')
                if sha256(data).hexdigest() != expected_sha:
                    raise RuntimeError(f'SHA256 divergente: {relative}')
                break
            except Exception:
                if attempt == 2:
                    raise
                sleep(3)
        dest.parent.mkdir(parents=True, exist_ok=True)
        temp = dest.with_suffix('.pdf.pending')
        temp.write_bytes(data)
        temp.rename(dest)
        print('Importado:', relative, len(data), 'bytes')

if __name__ == '__main__':
    main()
