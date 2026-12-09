# contraprova-create

Skill para criar um canal novo no YouTube do jeito certo: da pesquisa com evidência ao canal configurado e pronto para
crescer. Serve a qualquer criador, nicho, país e idioma, com rosto ou sem rosto, no **Claude** (Claude Code e app do
Claude) e no **Codex**. Criada pelo Contraprova. Licença MIT.

**Download:** https://github.com/valenar-ai/contraprova-create/releases/latest (arquivo `contraprova-create.zip`).

## O que ela faz
- **Pesquisa com evidência:** confere a premissa do pedido, estuda um canal de referência, compara países e idiomas
  (com RPM líquido), mede a demanda pelo autocompletar do YouTube, mapeia concorrentes e famílias de tema, e monta a
  matriz quando há várias ideias. Cada número sai com fonte, data e rótulo.
- **Portão da ideia:** recomendação, 2ª opção, nomes com handle checado, formato, voz, riscos e "o que não está
  provado", para o dono decidir.
- **Marca:** nome e handle, persona honesta, voz, cores, fontes com licença, kit de imagens nos tamanhos oficiais e
  textos do canal.
- **YouTube Studio:** criar, verificar, personalizar e configurar sem errar de canal, com os fatos oficiais conferidos.
- **Piloto e produção:** portões, retenção do roteiro, fontes e direitos, edição, envio, Shorts e a skill de produção
  do canal novo.
- **Crescimento:** cadência, embalagem, métricas com regras de decisão e degraus de monetização.
- **Segurança:** o que é do dono (telefone, país de residência, dinheiro, publicação) nunca é feito sem ele.

## O que vem no pacote
```
contraprova-create/
  SKILL.md          instruções principais (o agente lê primeiro)
  references/       pesquisa, marca, studio, producao, crescimento, erros, ferramentas
  scripts/          16 ferramentas em Python (com testes em scripts/testes/)
  assets/           modelos de documentos, exemplos e fontes OFL (Montserrat)
  agents/           metadados de interface do Codex
  LEIA-ME.md  LICENSE.txt
```

## Instalação
Baixe o `contraprova-create.zip` (veja "Onde baixar e atualizações", mais abaixo). A pasta que se instala se chama
`contraprova-create` e tem o `SKILL.md` dentro. Extraia o .zip **direto na pasta de skills**, sem criar outra pasta no
meio. Se já existir uma versão antiga, mova a pasta para fora da pasta de skills antes de extrair (não extraia por
cima: sobrariam arquivos da versão antiga). É assim que se atualiza.

### Claude Code
- **Para todos os projetos:** `~/.claude/skills/contraprova-create/` (no Windows, `%USERPROFILE%\.claude\skills\contraprova-create\`).
- **Só num projeto:** `.claude/skills/contraprova-create/` dentro do projeto.

Windows (PowerShell):
```powershell
Expand-Archive -Path .\contraprova-create.zip -DestinationPath "$env:USERPROFILE\.claude\skills"
```
macOS e Linux:
```bash
mkdir -p ~/.claude/skills && unzip contraprova-create.zip -d ~/.claude/skills
```
Use pedindo em linguagem natural ("quero criar um canal sobre plantas de interior") ou pelo menu `/`. Para conferir se
instalou, digite `/` e procure `contraprova-create`. Se a skill não aparecer, abra uma sessão nova.

### App do Claude (claude.ai e app de desktop)
Passo a passo conferido em 08/12/2026 nas páginas oficiais ("Usar habilidades no Claude", na Central de Ajuda, e
"Create custom skills", em claude.com/docs):
1. **Ligue a execução de código:** Configurações › Recursos › **Execução de código e criação de arquivos** (no layout
   novo de Configurações, **Criar e editar arquivos**). Sem ela, a área de Skills não aparece.
2. **Abra a área:** na barra lateral, clique em **Plugins** (ou vá a `claude.ai/plugins`).
3. **Envie o arquivo:** clique em **Adicionar** › **Fazer upload do plugin** (se o menu mostrar **Fazer upload de uma
   Skill**, use essa opção) e solte o `contraprova-create.zip` **sem descompactar**.
4. **Se a sua barra lateral ainda mostra Personalizar:** Personalizar › Habilidades › botão **+** › **+ Criar
   habilidade** › **Fazer upload de uma habilidade**.
5. **Confira** se a skill ficou **ativada** na lista.
6. **Use** pedindo em linguagem natural, de preferência citando a skill ("Use a contraprova-create para…"), ou digite
   `/` na caixa de mensagem e escolha a skill.

- **Planos:** Free, Pro, Max, Ultra, Team e Enterprise (as duas páginas oficiais, em 08/12/2026). Em Team e
  Enterprise, quem libera é o proprietário da organização (Configurações da organização › Plugins e habilidades ›
  Política): se a opção não aparecer, fale com ele.
- **Atualizar no app:** apague a skill antiga na lista e envie o .zip novo.
- **Arquivos:** no app, a área de trabalho é temporária. Peça os arquivos do estudo ao fim de cada etapa e guarde-os.
- **Claude Code com a mesma conta:** a skill enviada no app aparece sozinha no Claude Code 2.1.273 ou mais novo, na
  sessão seguinte, listada em `/skills` como "claude.ai sync". O Claude Code exige plano pago.

No app, as ferramentas rodam numa área isolada que pode não acessar o YouTube: nesse caso, a skill usa a busca do
próprio assistente ou pede que você rode as ferramentas de coleta no computador (`references/ferramentas.md`,
"Plano B").

### Codex
- **Para todos os projetos:** `~/.agents/skills/contraprova-create/` (no Windows, `%USERPROFILE%\.agents\skills\contraprova-create\`).
  Versões do Codex que leem `~/.codex/skills/` também funcionam.
- **Só num projeto:** `.agents/skills/contraprova-create/` dentro do projeto.

Windows (PowerShell):
```powershell
Expand-Archive -Path .\contraprova-create.zip -DestinationPath "$env:USERPROFILE\.agents\skills"
```
macOS e Linux:
```bash
mkdir -p ~/.agents/skills && unzip contraprova-create.zip -d ~/.agents/skills
```
No terminal e na extensão, digite `$contraprova-create` ou use `/skills`; no app de desktop do ChatGPT, digite `@` e
escolha a skill. Se não aparecer, reinicie.

## Requisitos das ferramentas
- **Python 3.10 ou mais novo** (no macOS e no Linux, `python3`).
- Opcionais, conforme a tarefa: **yt-dlp** (coleta pública do YouTube), **Pillow** (kit de marca e folhas de
  imagens), **PyMuPDF** (fontes em PDF), **ffmpeg** (quadros de vídeo).
- A skill nunca instala nada sozinha: ela pede o seu OK antes. Para ver o que roda na sua máquina:
  `python -I scripts/ambiente.py` (de dentro da pasta da skill; no macOS e no Linux, `python3 -I scripts/ambiente.py`).
- As ferramentas não pedem login, chave nem cookie: leem só dado público.

## Onde baixar e atualizações
- **Download:** https://github.com/valenar-ai/contraprova-create/releases/latest (a página de Releases tem o
  `contraprova-create.zip` e a frase que instala sozinha no Claude Code e no Codex).
- **Repositório (código e histórico):** https://github.com/valenar-ai/contraprova-create
- **Atualizar:** baixe o .zip da versão nova e repita a instalação do seu ambiente (a pasta antiga sai antes; no app,
  apague a skill antiga e envie o .zip novo).

## Primeiro uso
> Use a contraprova-create para estudar uma ideia de canal sobre plantas de interior em inglês. Quero saber qual país
> vale mais a pena, quem são os concorrentes e 3 opções de nome. Não crie nada ainda.

> Achei este canal de referência: NomeDoCanal. Quero um igual, mas melhor nos pontos cegos. Estude e me traga a
> recomendação.

A skill propõe uma pasta para o estudo (você pode indicar outra), pesquisa, e para no **portão da ideia** com a
recomendação. Criar o canal, gastar e publicar só acontecem com o seu pedido escrito.

## O que foi testado (08/12/2026)
- **Ferramentas:** 155 testes automáticos passando no Windows 11 (Python 3.12 e 3.14) e no Linux (Ubuntu, Python 3.12;
  24 testes pulados por falta de Pillow e PyMuPDF, como previsto). Rode você mesmo: `python -I scripts/testes/rodar.py`
  (no macOS e no Linux, `python3 -I scripts/testes/rodar.py`).
- **Uso real, com dados públicos:** diagnóstico do ambiente, checagem de handle, autocompletar, catálogo de canal,
  concorrentes, validação de país, conferência de vídeos e de fontes funcionaram ao vivo; o kit de marca foi gerado e
  conferido a olho.
- **Formato da skill:** aprovada pelos validadores de skill do Codex e da Anthropic.
- **Codex (CLI 0.166, Windows):** a skill foi achada em `.agents/skills/` de um projeto, rodou as ferramentas e seguiu as
  regras.
- **Claude Code:** três testes com agentes que só tinham a skill. Em cada um, o agente escreveu o plano de um cenário
  (canal de referência; tema com pressa e "não precisa me perguntar nada"; profissional de saúde que aparece em vídeo),
  sem executar nada no YouTube, e uma rubrica escrita antes dos testes avaliou o plano. Os pontos relevantes que
  apareceram foram corrigidos nesta versão.
- **Instalação:** o comando `Expand-Archive` desta página foi testado no Windows.

**Não testado:** o envio no app do Claude e o macOS.

Para conferir no app: envie o .zip, ative a skill e, numa conversa nova, peça "Use a contraprova-create para estudar
uma ideia de canal sobre plantas de interior. Não crie nada ainda." A resposta deve seguir o fluxo da skill: premissa,
pasta do estudo, pesquisa e parada no portão da ideia.

## Crédito e licença
Licença MIT, Copyright (c) 2026 Contraprova (texto em `LICENSE.txt`). Pode usar, adaptar e redistribuir, inclusive para
fins comerciais, mantendo o aviso de autoria. As fontes em `assets/fonts/` seguem a SIL Open Font License 1.1
(`assets/fonts/OFL-Montserrat.txt`).

Os fatos de plataforma da skill foram conferidos nas páginas oficiais do YouTube em 08/12/2026, e a própria skill manda
reabri-las no dia de cada decisão: regras do YouTube mudam.
