# Ferramentas: requisitos, comandos, ambientes e plano B

Os scripts ficam em `scripts/`, dentro da pasta da skill. Rode cada um pelo caminho completo da pasta onde a skill foi
instalada (ex.: `~/.claude/skills/contraprova-create/scripts/` no Claude Code, `~/.agents/skills/contraprova-create/scripts/`
no Codex) e grave a saída **na pasta do estudo**, nunca na pasta da skill nem só na pasta temporária. Todos têm `--help`.

## Requisitos
| Item | Para quê | Obrigatório? |
|---|---|---|
| Python 3.10 ou mais novo | Todas as ferramentas | Sim |
| yt-dlp (no PATH, ou o módulo `yt_dlp`) | `catalogo_canal`, `concorrentes`, `validar_pais` e o dono no `checar_handle` | Para coletar do YouTube |
| Pillow | `gerar_marca`, `folha_contato` | Para as imagens |
| PyMuPDF | PDF no `conferir_fontes` | Só para fonte em PDF |
| ffmpeg / ffprobe | Grade de quadros de hook; conferir duração de vídeo | Opcional |

**Instalar é baixar programa de terceiro: peça o OK do dono antes,** dizendo o que, de onde e o tamanho. Comandos usuais:
`python -m pip install -U yt-dlp`, `python -m pip install pillow`, `python -m pip install pymupdf`. Atualizar o yt-dlp
também pede OK. Nenhuma ferramenta instala nada sozinha.

**Comece pelo diagnóstico:** `python -I scripts/ambiente.py` diz o que roda aqui (Python, yt-dlp e a idade da versão,
ffmpeg, Pillow, PyMuPDF e o acesso ao YouTube).

**Sistemas:** no macOS e no Linux, troque `python` por `python3`. No Windows, `py -3` também serve; se `python` não
estiver no PATH, use o caminho completo do Python. Rode sempre com `-I` (modo isolado): ele não carrega código da pasta
dos dados baixados. As ferramentas não gravam `__pycache__` na pasta da skill (desligam o bytecode por dentro), então
`-B` é opcional.

## Ambientes e plano B
| Ambiente | O que funciona | Plano B |
|---|---|---|
| Claude Code ou Codex no computador | Tudo, com yt-dlp e rede | Sem yt-dlp, ou yt-dlp antigo falhando: instalar ou atualizar só com o OK do dono. Sem o OK (dono fora do ar), siga com coleta manual rotulada (busca do assistente) ou marque [NÃO COLETADO], e deixe o pedido de OK na mensagem |
| App do Claude (área isolada de execução) | Método, modelos, `conferir_*`, `calcular`, `matriz`, `novo_estudo` (na pasta da conversa) e, com Pillow, `gerar_marca` e `folha_contato` | Sem acesso ao YouTube (o `ambiente.py` mostra): pesquisa pelas ferramentas de busca e navegação do próprio assistente, rotulada "coleta manual" em cada dado, ou o dono roda as ferramentas de coleta no computador e manda as pastas `dados/` |
| Sem nenhuma ferramenta de navegador | Toda a pesquisa por script e todo o texto | Studio: guie o dono tela a tela e peça a confirmação de cada passo (prints ajudam) |

## As ferramentas
| Ferramenta | Faz | Saídas |
|---|---|---|
| `ambiente.py [--sem-rede] [--json A]` | Diagnóstico do ambiente | tabela (e JSON) |
| `novo_estudo.py --pasta P --nome N [--slug S]` | Cria `P/canal-<slug>/` a partir dos modelos, sem sobrescrever nada | a árvore do estudo |
| `checar_handle.py nome1 nome2 [--sem-dono] [--json A]` | Regra oficial do handle + HTTP da página pública + dono, se ocupado | tabela |
| `autocompletar.py --mercado gl:hl --semente "…" --saida D [--categorias C] [--sem-alfabeto] [--fonte yt\|google\|ambos] [--sem-ia]` ou `--offline bruto.json` | Autocompletar por mercado, alfabeto inteiro, leitura por semente, categorias depois da semente | `autocomplete-bruto.json`, `autocomplete.csv`, `por-semente.md/.json`, `contagem.csv` |
| `catalogo_canal.py CANAL --saida D [--sobre] [--max N]` ou `--offline D/raw` | Canal de referência completo e estatísticas | `raw/`, `videos.csv`, `resumo.json`, `resumo.md` |
| `concorrentes.py A B … --saida D [--sobre] [--lang pt] [--palavras-unicode] [--stop-extra "…"] [--semanas 12]` ou `--offline D/raw` | Mapa de concorrentes, lift, números de abertura | `raw/`, `concorrentes.csv`, `resumo.json`, `resumo.md` |
| `validar_pais.py --config mercados.json --saida D` ou `--offline D/raw [--inscritos canais.json]` | Buscas por mercado, títulos originais, hits, canais pequenos com hit, tabela por consulta | `raw/`, `resumo_buscas.json`, `canais_checados.json`, `por_consulta.json`, `resumo.md` |
| `familias.py --dados D --familias F --saida S [--excluir X]` | Famílias de tema, mediana sem o dominante | `familias.json`, `familias.md` |
| `matriz.py --csv M --saida S` | Confere notas e bases, soma e ordena | `matriz.md`, `matriz-avaliada.csv` |
| `calcular.py horas\|narracao\|rpm\|capacidade …` | Horas do YPP, caracteres de voz, RPM líquido, capacidade | texto |
| `conferir_textos.py --arquivo metadados.md` (ou `--titulo`, `--descricao`, `--tags`, `--duracao`, `--descricao-canal`, `--palavras-chave`, `--sem-avancados`) | Limites oficiais, capítulos, hashtags, links | tabela de achados |
| `conferir_ativos.py --pasta marca/assets` (ou `--avatar`, `--banner`, `--marca-dagua`, `--thumb`, `--thumb-short`) | Formato, tamanho, peso e área segura das imagens | tabela de achados |
| `conferir_fontes.py episodios/epNN-slug [--tsv T] [--sem-cache]` | Trecho literal de cada fonte (HTML ou PDF) | `checagem-resultado.txt` |
| `conferir_videos.py ID_OU_LINK … [--lista L] [--canal H]` | IDs e links pelo oEmbed, canal do vídeo | tabela |
| `gerar_marca.py --config marca/marca.json --saida marca/assets [ativos…]` | Kit de marca e conferência no fim | PNG/JPG em `marca/assets/` |
| `folha_contato.py --modo concorrentes\|legibilidade\|avatar --imagens … --saida A [--csv videos.csv]` | Folhas de thumbs e prévia do avatar | uma imagem |

Códigos de saída: 0 = ok; 1 = achou problema ou a coleta falhou; 2 = uso errado. As ferramentas de coleta gravam o bruto
em `raw/` dentro da saída e têm `--offline` para reler sem rede.

**Exemplos** (PowerShell; no bash, a mesma linha com `/`):
```
python -I scripts/novo_estudo.py --pasta "C:/Canais" --nome "Plantas de interior"
python -I scripts/autocompletar.py --mercado us:en --mercado gb:en-GB --semente "houseplant" --saida C:/Canais/canal-plantas-de-interior/dados/autocompletar
python -I scripts/concorrentes.py CanalUm CanalDois --sobre --saida C:/Canais/canal-plantas-de-interior/dados/concorrentes
python -I scripts/checar_handle.py NomeUm NomeDois
python -I scripts/conferir_ativos.py --pasta C:/Canais/canal-plantas-de-interior/marca/assets
```

## Cuidados no terminal
- **PowerShell e `@`:** `@nome` sem aspas é "splatting" e some sem aviso. Escreva o handle **sem `@`** (as ferramentas
  aceitam) ou entre aspas simples (`'@nome'`).
- **PowerShell 5.1 e `curl`:** `curl` é apelido do `Invoke-WebRequest`. Use `curl.exe`, e `-o NUL` no lugar de
  `-o /dev/null`.
- **Acentos:** as ferramentas escrevem UTF-8 quando a saída vai para outro programa. Se o PowerShell 5.1 mostrar acento
  trocado ao redirecionar, rode antes `[Console]::OutputEncoding = [Text.Encoding]::UTF8`.
- **Caminho com espaço:** entre aspas.
- **JSON com regex escrito pelo terminal:** num heredoc, `\\b` pode virar `\b`, que no JSON é um caractere de controle
  válido; a regex quebra sem erro nenhum. Grave os JSON de configuração com a ferramenta de arquivo e confira que
  abrem (`python -c "import json; json.load(open('arquivo.json', encoding='utf-8'))"`).

## Limites da coleta
- No máximo **2 coletas do yt-dlp ao mesmo tempo.** No 1º "Sign in to confirm you're not a bot", pare a extração de
  vídeo e marque [NÃO COLETADO]; as listagens costumam continuar funcionando.
- **Nunca `--cookies-from-browser`:** são os cookies da conta do dono, e o IP é o do uso normal dele.
- Legenda em passada separada dos metadados (o 429 da legenda derruba o vídeo inteiro).
- Conte pelos arquivos depois de cada coleta.
- O pedido de estudar um canal cobre os metadados públicos; vídeo, trecho de vídeo e atualização de ferramenta pedem
  OK, com nome, origem e tamanho.

## Operação de lotes longos
- Com coleta rodando, não edite a ferramenta que ela usa: edite uma cópia ou espere acabar.
- Espere por **arquivo** (ex.: `until [ -f saida/resumo.md ]`), nunca por nome de processo, que pode casar com a própria
  linha de comando da espera.
- Depois de parar uma tarefa, confira se sobrou processo e encerre **pelo PID exato**, nunca por nome.
- Lote que custa dinheiro (GPU, crédito de voz) roda destacado da sessão, com log, e é conferido de hora em hora.

## Testes das ferramentas
`python -I scripts/testes/rodar.py` roda todos os testes (sem rede e sem dados privados; os que precisam de Pillow ou
PyMuPDF são pulados quando eles faltam). Rode depois de qualquer mudança numa ferramenta.
