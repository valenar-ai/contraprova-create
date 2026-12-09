# Contraprova Create

**Crie um canal no YouTube com inteligência artificial, com prova em cada decisão.**

A `contraprova-create` é uma *skill*: um pacote de instruções e ferramentas que ensina o seu assistente de IA (Claude ou
Codex) a estudar uma ideia de canal e levá-la até o canal pronto para crescer. Você não precisa saber programar: você
conversa, e o assistente segue o método.

Feita pelo [Contraprova](https://www.youtube.com/@ocontraprova). Gratuita, licença MIT.

**Baixar:** [contraprova-create.zip](https://github.com/valenar-ai/contraprova-create/releases/download/v1.0.0/contraprova-create.zip)
(versão 1.0.0) · [todas as versões](https://github.com/valenar-ai/contraprova-create/releases)

## O que ela faz
- **Pesquisa antes de qualquer coisa:** confere se a sua ideia faz sentido, estuda canais parecidos e concorrentes,
  compara países e idiomas e vê o que as pessoas digitam na busca do YouTube. Cada número vem com a fonte e a data.
- **Para antes de criar:** apresenta a recomendação, uma segunda opção, nomes com o @ conferido, o formato, a voz, os
  riscos e o que ainda não está provado. Você decide.
- **Marca:** nome, textos do canal e imagens (banner, foto e miniaturas) nos tamanhos oficiais.
- **Canal e crescimento:** configurar o YouTube sem mexer no canal errado, produzir com fontes e direitos, acompanhar os
  números e entender quando dá para ganhar dinheiro.

**O que ela não faz sozinha:** a skill instrui o assistente a nunca digitar o código do telefone nem preencher o país de
residência (isso é com você) e a só gastar, publicar ou criar conta em outro serviço com o seu pedido escrito. Quando
você pede para "subir" um vídeo, ele entra como **Não listado**. Continue lendo cada autorização antes de aprovar.

## Onde usar

| Onde | Plano necessário | Como instalar |
| --- | --- | --- |
| Claude Code, inclusive a aba **Code** do [app do Claude](https://claude.com/download) | Pago: o Claude Code não está no plano gratuito | Uma frase (abaixo) |
| [Codex](https://openai.com/codex/) (app, extensão ou terminal) | Incluído nos planos do ChatGPT; no gratuito, com limite menor e, pela [página de preços](https://learn.chatgpt.com/docs/pricing), no app de computador (pode estar em liberação) | Uma frase (abaixo) |
| App do Claude, na conversa comum (site ou computador) | Free, Pro, Max, Ultra, Team ou Enterprise, com a execução de código ligada | Enviar o .zip |

Planos e limites são da Anthropic e da OpenAI e podem mudar (conferido em 08/12/2026).

**Precisa de Python 3.10 ou mais novo** para as ferramentas ([python.org/downloads](https://www.python.org/downloads/)).
Sem ele, a skill instala e o método funciona, mas as ferramentas não rodam.

## Instalar com uma frase (Claude Code ou Codex)
1. Abra uma conversa nova **no seu computador**: no app do Claude, aba **Code**, com o ambiente **Local**; no Codex,
   o app, o terminal ou a extensão. Não cole a frase na conversa comum do app nem numa sessão na nuvem: assim a skill
   não vai para o seu computador.
2. Copie a frase da sua ferramenta, inteira, e cole.
3. Leia cada pedido antes de aprovar. É normal ele pedir para: baixar o arquivo do github.com, gravar na pasta de skills
   e rodar o `ambiente.py` (que testa a internet no YouTube e no Google). **Recuse** se aparecer senha, cartão, acesso de
   administrador, desligar o antivírus ou qualquer outra coisa, e não use "aprovar tudo".
4. Quando terminar, abra uma **conversa nova**.

A conferência do **SHA-256** (a "impressão digital" do arquivo) vem antes de extrair ou rodar qualquer coisa. Se o
assistente pular essa ordem, substituir sem perguntar, instalar algo ou rodar outro script, recuse.

**Claude Code:**

```text
Instale a skill contraprova-create v1.0.0 para mim. Baixe https://github.com/valenar-ai/contraprova-create/releases/download/v1.0.0/contraprova-create.zip e, antes de extrair, confira se o SHA-256 do arquivo é 6cc8414e0c2c5320795aee6ac537e6b45505330ca8e7ec6a2426960c74d0315b; se não for, pare e me avise. Se já existir uma pasta contraprova-create na pasta de skills, pare e me pergunte; com o meu OK, mova a antiga para fora da pasta de skills, sem misturar arquivos. Depois extraia o .zip dentro da pasta de skills do Claude Code (Windows: %USERPROFILE%\.claude\skills; Mac e Linux: ~/.claude/skills): o .zip já traz a pasta contraprova-create, então o arquivo deve ficar em skills/contraprova-create/SKILL.md, sem outra pasta no meio. Se houver Python 3.10 ou mais novo, rode só o scripts/ambiente.py dessa pasta com python -I, sem administrador; não instale nada sem me pedir. No fim, diga em palavras simples se deu certo (o que for opcional não é erro) e me lembre de abrir uma conversa nova.
```

**Codex:**

```text
Instale a skill contraprova-create v1.0.0 para mim. Baixe https://github.com/valenar-ai/contraprova-create/releases/download/v1.0.0/contraprova-create.zip e, antes de extrair, confira se o SHA-256 do arquivo é 6cc8414e0c2c5320795aee6ac537e6b45505330ca8e7ec6a2426960c74d0315b; se não for, pare e me avise. Se já existir uma pasta contraprova-create na pasta de skills, pare e me pergunte; com o meu OK, mova a antiga para fora da pasta de skills, sem misturar arquivos. Depois extraia o .zip dentro da pasta de skills do Codex (Windows: %USERPROFILE%\.agents\skills; Mac e Linux: ~/.agents/skills): o .zip já traz a pasta contraprova-create, então o arquivo deve ficar em skills/contraprova-create/SKILL.md, sem outra pasta no meio. Se houver Python 3.10 ou mais novo, rode só o scripts/ambiente.py dessa pasta com python -I, sem administrador; não instale nada sem me pedir. No fim, diga em palavras simples se deu certo (o que for opcional não é erro) e me lembre de abrir uma conversa nova.
```

**Para conferir:** no Claude Code, digite `/` e procure `contraprova-create`; no Codex, `/skills` ou
`$contraprova-create` (no app de computador do ChatGPT, digite `@`). Não apareceu? Abra uma conversa nova ou reinicie.

## Instalar no app do Claude (conversa comum)
1. Ligue a execução de código: **Configurações › Recursos › Execução de código e criação de arquivos** (no layout novo,
   **Criar e editar arquivos**). Em Team e Enterprise, quem libera é o proprietário, em Configurações da organização ›
   Plugins e habilidades › Política.
2. Na barra lateral, clique em **Plugins** (ou abra `claude.ai/plugins`).
3. **Adicionar › Fazer upload do plugin** (se o menu mostrar **Fazer upload de uma Skill**, use essa opção) e solte o
   `contraprova-create.zip` **sem descompactar**.
4. Se a sua barra lateral ainda mostra **Personalizar**: Personalizar › Habilidades › **+** › **+ Criar habilidade** ›
   **Fazer upload de uma habilidade**.
5. Confira se a skill ficou ativada.

No app, a área de trabalho é temporária: peça os arquivos do estudo ao fim de cada etapa e guarde-os.

## Instalar à mão
1. Baixe o .zip e confira a impressão digital. No Windows, abra o PowerShell na pasta do arquivo (botão direito na
   pasta › Abrir no Terminal) e rode:

```powershell
Get-FileHash .\contraprova-create.zip
```

O valor tem de ser `6cc8414e0c2c5320795aee6ac537e6b45505330ca8e7ec6a2426960c74d0315b` (maiúsculas ou minúsculas tanto faz).

2. Se já existir uma versão antiga, mova a pasta `contraprova-create` para fora da pasta de skills.
3. Extraia direto na pasta de skills (o .zip já traz a pasta `contraprova-create`):

```powershell
Expand-Archive -Path .\contraprova-create.zip -DestinationPath "$env:USERPROFILE\.claude\skills"
```

No macOS e no Linux (se faltar o `unzip`, instale-o ou extraia pelo gerenciador de arquivos):

```bash
mkdir -p ~/.claude/skills && unzip contraprova-create.zip -d ~/.claude/skills
```

Para o Codex, troque `.claude` por `.agents`. Para conferir, o arquivo `skills/contraprova-create/SKILL.md` precisa existir.

## Primeiro uso
> Use a contraprova-create para estudar uma ideia de canal sobre plantas de interior em inglês. Quero saber qual país
> vale mais a pena, quem são os concorrentes e 3 opções de nome. Não crie nada ainda.

Também funciona partindo de uma referência: *"Achei este canal: NomeDoCanal. Quero um igual, mas melhor nos pontos
cegos."*

## Requisitos
- Python 3.10 ou mais novo (no macOS e no Linux, o comando costuma ser `python3`).
- Opcionais, conforme a tarefa: yt-dlp, Pillow, PyMuPDF e ffmpeg. Nada é instalado sem o seu OK.
- As ferramentas não pedem login, chave nem cookie: leem só dados públicos.

## Atualizar ou remover
- **Atualizar:** use a frase da versão nova (ela pergunta antes de mexer) ou, no app, apague a skill antiga e envie o
  .zip novo.
- **Remover:** apague a pasta `contraprova-create` da pasta de skills, ou remova a skill no app.

## Para desenvolvedores
- `contraprova-create/`: a skill. O `LEIA-ME.md` dentro dela explica tudo, inclusive o que foi e o que não foi testado.
- `ferramentas/empacotar.py`: refaz o .zip do release, byte a byte igual em qualquer sistema:
  `python -I ferramentas/empacotar.py contraprova-create contraprova-create.zip`.

## Licença
MIT, © 2026 Contraprova (`LICENSE`). As fontes em `contraprova-create/assets/fonts/` seguem a SIL Open Font License 1.1.
Os canais criados com a skill são de quem os cria; não são revisados nem endossados pelo Contraprova.
