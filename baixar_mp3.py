#!/usr/bin/env python3
"""
Baixar MP3 a partir de links do YouTube ou do Spotify.

Uso (via Docker, veja README.md):
    docker compose run --rm mp3-downloader <link1> [link2] [link3] ...
    docker compose run --rm mp3-downloader -o pasta_destino <link>

Links do Spotify não são baixados diretamente (o Spotify não permite: os
streams são protegidos). Em vez disso, os metadados da faixa são lidos do
Spotify e o áudio equivalente é buscado e baixado do YouTube (via spotdl).

Aviso: baixe apenas conteúdo que você tem permissão de baixar
(vídeos/músicas próprios, com licença livre, ou conforme os termos do
YouTube/Spotify e a lei do seu país). Baixar material protegido por
direitos autorais sem autorização pode violar os Termos de Serviço
dessas plataformas e a legislação de direitos autorais.
"""

import argparse
import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

try:
    import yt_dlp
except ImportError:
    print("Erro: yt-dlp não está instalado.")
    print("Instale com: pip install -r requirements.txt")
    sys.exit(1)


ARQUIVO_CHECK_VERSAO = "/app/downloads/.cache/yt_dlp_check.json"
INTERVALO_CHECK_DIAS = 7


def avisar_se_yt_dlp_desatualizado():
    """Verifica 1x por semana (no máximo) se há uma versão nova do yt-dlp no
    PyPI e avisa o usuário, sem interromper o download.

    O YouTube muda a extração com frequência e o yt-dlp instalado na imagem
    Docker fica parado desde o build, então versões antigas passam a dar
    erro 403. O resultado da última checagem fica salvo em
    ARQUIVO_CHECK_VERSAO (dentro do volume ./downloads) para não fazer uma
    chamada de rede a cada execução.
    """
    agora = datetime.now(timezone.utc)
    ultimo_check = None

    if os.path.exists(ARQUIVO_CHECK_VERSAO):
        try:
            with open(ARQUIVO_CHECK_VERSAO, "r") as f:
                ultimo_check = datetime.fromisoformat(json.load(f)["ultimo_check"])
        except Exception:
            ultimo_check = None

    if ultimo_check and agora - ultimo_check < timedelta(days=INTERVALO_CHECK_DIAS):
        return

    try:
        with urllib.request.urlopen("https://pypi.org/pypi/yt-dlp/json", timeout=5) as resp:
            versao_pypi = json.load(resp)["info"]["version"]
    except Exception:
        return  # sem internet/PyPI fora do ar: tenta de novo na próxima execução

    os.makedirs(os.path.dirname(ARQUIVO_CHECK_VERSAO), exist_ok=True)
    with open(ARQUIVO_CHECK_VERSAO, "w") as f:
        json.dump({"ultimo_check": agora.isoformat(), "versao_pypi": versao_pypi}, f)

    def normalizar(versao):
        return [int(parte) for parte in versao.split(".")]

    versao_instalada = yt_dlp.version.__version__
    if normalizar(versao_instalada) != normalizar(versao_pypi):
        print(
            f"[aviso] yt-dlp instalado ({versao_instalada}) está desatualizado "
            f"(última versão: {versao_pypi}).\n"
            "         Se os downloads começarem a falhar (ex. erro 403), rode:\n"
            "         docker compose build --no-cache\n"
        )


def eh_link_spotify(link):
    return "open.spotify.com" in link or link.startswith("spotify:")


def baixar_mp3(links, pasta_destino="downloads", qualidade="0"):
    """
    Baixa o áudio de uma lista de links do YouTube e salva como MP3.

    qualidade: '0' = melhor qualidade disponível (VBR mais alto),
               '192' = 192 kbps, etc. (padrão do yt-dlp/ffmpeg)
    """
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": f"{pasta_destino}/%(title)s.%(ext)s",
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": qualidade,
            }
        ],
        "noplaylist": True,
        "quiet": False,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        for link in links:
            print(f"\nBaixando: {link}")
            try:
                ydl.download([link])
            except Exception as e:
                print(f"Falha ao baixar {link}: {e}")


def baixar_spotify(links, pasta_destino="downloads", qualidade="0"):
    """
    Baixa faixas/playlists/álbuns do Spotify via spotdl (áudio vem do
    YouTube, encontrado a partir dos metadados do Spotify).

    Um link de playlist ou álbum baixa todas as faixas.
    """
    for link in links:
        print(f"\nBaixando (Spotify): {link}")
        comando = [
            sys.executable,
            "-m",
            "spotdl",
            "download",
            link,
            "--output",
            f"{pasta_destino}/{{title}}.{{output-ext}}",
            "--format",
            "mp3",
        ]
        if qualidade != "0":
            comando += ["--bitrate", f"{qualidade}k"]

        try:
            subprocess.run(comando, check=True)
        except Exception as e:
            print(f"Falha ao baixar {link}: {e}")


def main():
    parser = argparse.ArgumentParser(
        description="Baixa MP3 a partir de links do YouTube ou do Spotify."
    )
    parser.add_argument("links", nargs="+", help="Um ou mais links do YouTube ou do Spotify")
    parser.add_argument(
        "-o", "--output", default="downloads", help="Pasta de destino (padrão: downloads)"
    )
    parser.add_argument(
        "-q",
        "--qualidade",
        default="0",
        help="Qualidade do MP3: '0' = melhor disponível, ou kbps ex. '192' (padrão: 0)",
    )
    args = parser.parse_args()

    avisar_se_yt_dlp_desatualizado()

    links_spotify = [link for link in args.links if eh_link_spotify(link)]
    links_youtube = [link for link in args.links if not eh_link_spotify(link)]

    if links_spotify:
        baixar_spotify(links_spotify, pasta_destino=args.output, qualidade=args.qualidade)
    if links_youtube:
        baixar_mp3(links_youtube, pasta_destino=args.output, qualidade=args.qualidade)


if __name__ == "__main__":
    main()
