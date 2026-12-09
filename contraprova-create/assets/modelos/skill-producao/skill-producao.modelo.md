---
name: {{SLUG}}-videos
description: "Troque por até 200 caracteres, sem os sinais de menor e maior: quando usar (produzir, revisar, publicar episódios e Shorts do canal {{NOME}})."
---

<!-- COMO USAR ESTE MODELO
1. Crie a pasta {{SLUG}}-videos/ onde o dono instala as skills e salve este arquivo nela como SKILL.md.
2. O name do cabeçalho tem de ser igual ao nome da pasta. A description vai até 200 caracteres (limite do app do
   Claude), sem os sinais de menor e maior; se tiver dois-pontos, mantenha as aspas.
3. Preencha com o que o piloto (EP01) MEDIU. Nada de etapa que não foi testada.
4. Apague este comentário. Teste a skill com um agente sem contexto contra uma rubrica escrita antes do teste. -->

# {{SLUG}}-videos: produção e publicação de {{NOME}}

Canal: {{NOME}} · handle: <!-- @ --> · ID: <!-- UC... --> · idioma: <!-- --> · pasta: <!-- caminho do projeto -->

**Não use para** criar outro canal: use a contraprova-create.

## Quem decide
O dono decide pauta, título, publicação e gastos. Dispensa vale só para o que nomeia e para aquele episódio. O portão 2
só cai com frase escrita que diga isso.

## Portões
1. **Portão 1:** roteiro, títulos, duração prevista e orçamento (teto do dono).
2. **Amostra de ritmo** de 30 a 60 s aprovada.
3. **Portão 2:** o dono assiste à revisão antes do envio.
4. **Público:** com OK, depois da espera mínima (ou Programar no Studio).

## Etapas (medidas no EP01)
| # | Etapa | Ferramenta e comando | Saída | Tempo medido |
|---|---|---|---|---|
| 1 | Pauta e fontes | <!-- --> | `episodios/epNN-slug/fontes.md` | <!-- --> |
| 2 | Roteiro com retenção | <!-- --> | `roteiro.md` | |
| 3 | Checagem literal | `conferir_fontes.py episodios/epNN-slug` | `checagem-resultado.txt` | |
| 4 | Voz ou gravação | <!-- --> | | |
| 5 | Imagem e movimento | <!-- --> | `direitos.csv` sem "a conferir" | |
| 6 | Edição (amostra de ritmo primeiro) | <!-- --> | | |
| 7 | QA (um quadro de cada tipo de plano) | <!-- --> | | |
| 8 | Revisão para o portão 2 | <!-- --> | | |
| 9 | Envio, Shorts, post | Studio pela URL do canal | `publicacao.md` | |

## Retenção (regras do canal)
- Cold open de até ~110 palavras, com promessa contável; ato 1 antes de 0:50, sem 2ª introdução.
- A cada 60–90 s: pergunta direta, número repetido, mito corrigido ou cena concreta.
- Fonte na tela, não na fala; fecho curto, sem recontar.
- <!-- regras medidas na curva deste canal -->

## Regras de fato e de imagem
- Todo número tem fonte (também em capítulo, thumb, título, Short e cartela).
- Coisa com nome = foto com licença, mapa de dados ou plano de contexto, nunca IA.
- <!-- -->

## Publicação
- "Suba" = Não listado. Público só com OK.
- Shorts: <!-- quantos por episódio (ordem do dono) -->, vídeo relacionado apontando para o episódio, públicos só depois
  dele.
- IDs copiados do Studio e conferidos (`conferir_videos.py`).
- Divulgação de IA do canal: <!-- Sim / Não, e o motivo -->.

## Erros que já custaram caro (neste canal)
| Data | Erro | Regra |
|---|---|---|
| <!-- --> | <!-- --> | <!-- --> |

## Medidas
| Episódio | Horas totais | Custo | Observação |
|---|---|---|---|
| EP01 | <!-- --> | <!-- --> | <!-- --> |
