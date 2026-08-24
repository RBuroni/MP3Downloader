# MP3 Downloader

Baixe áudio do YouTube ou do Spotify e salve como MP3, direto da linha de
comando — rodando 100% dentro de um container Docker, sem precisar instalar
`ffmpeg`, `yt-dlp` ou qualquer outra dependência no seu sistema.

## Funcionalidades

- Baixa áudio de vídeos do YouTube e converte para MP3.
- Aceita links de faixa, playlist ou álbum do Spotify (o áudio é encontrado
  e baixado do YouTube a partir dos metadados, já que o Spotify não permite
  baixar diretamente — veja [Como funciona o suporte a Spotify](#como-funciona-o-suporte-a-spotify)).
- Suporta múltiplos links na mesma chamada, misturando YouTube e Spotify.
- Pasta de destino e qualidade do MP3 configuráveis.
- Nenhuma dependência instalada no host: tudo roda isolado no container.

## Requisitos

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (com o
  plugin `docker compose`, incluído por padrão em instalações recentes).

## Instalação

```bash
git clone https://github.com/RBuroni/MP3Downloader.git
cd MP3Downloader
docker compose build
```

Rode `docker compose build` de novo sempre que `baixar_mp3.py` ou
`requirements.txt` forem alterados.

### Mantendo o yt-dlp atualizado

O YouTube muda a extração de vídeos com frequência, e o `yt-dlp` instalado
na imagem Docker fica parado desde o `build` — depois de um tempo isso
pode causar erro `403 Forbidden` ao baixar. Por isso, o script confere
(no máximo 1x por semana) se há uma versão mais nova no PyPI e avisa no
terminal quando a instalada estiver desatualizada. Se aparecer esse aviso
(ou um erro 403), rode:
```bash
docker compose build --no-cache
```

## Uso

Baixar um vídeo do YouTube:
```bash
docker compose run --rm mp3-downloader "https://www.youtube.com/watch?v=XXXXXXXXXXX"
```

Baixar vários links de uma vez (pode misturar YouTube e Spotify):
```bash
docker compose run --rm mp3-downloader "link1" "link2" "link3"
```

Escolher pasta de destino (precisa estar sob `/app/downloads` dentro do
container para aparecer no host):
```bash
docker compose run --rm mp3-downloader -o downloads/subpasta "link"
```

Escolher qualidade (padrão é a melhor disponível):
```bash
docker compose run --rm mp3-downloader -q 192 "link"
```

Os arquivos MP3 são salvos por padrão na pasta `downloads/` do projeto,
graças ao volume mapeado no `docker-compose.yml`.

## Links do Spotify

Links de faixa, playlist ou álbum do Spotify também são aceitos:
```bash
docker compose run --rm mp3-downloader "https://open.spotify.com/track/XXXXXXXXXXXX"
```

Um link de playlist ou álbum baixa todas as faixas de uma vez.

### Como funciona o suporte a Spotify

O Spotify não permite baixar o áudio diretamente (os streams são
protegidos). Por isso, para links do Spotify o script lê os metadados da
faixa (título, artista, álbum) e busca/baixa o áudio equivalente do
YouTube, usando o [spotdl](https://github.com/spotDL/spotify-downloader).
O resultado é um MP3 salvo localmente, assim como no fluxo do YouTube.

## Aviso legal

Baixe apenas conteúdo que você tem permissão de baixar (vídeos/músicas
próprios, conteúdo com licença livre, ou conforme os Termos de Serviço do
YouTube/Spotify e a legislação de direitos autorais do seu país). Este
projeto é uma ferramenta genérica de uso pessoal; a responsabilidade pelo
uso é de quem executa o script.

## Licença

Distribuído sob a licença MIT — veja [LICENSE](LICENSE) para mais detalhes.
