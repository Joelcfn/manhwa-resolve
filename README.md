# Manhwa Resolve

Transforma um link de capítulo numa pasta de trabalho com PDF, PNGs originais, recortes e uma timeline de fotografias editáveis no DaVinci Resolve. Cada imagem pode ser movida, prolongada ou substituída. Não produz MP4.

## Windows • modo automático sem IA

**[Descarregar o programa em ZIP](https://github.com/Joelcfn/manhwa-resolve/releases/latest/download/Manhwa-Resolve-Windows.zip)** · [Código completo](https://github.com/Joelcfn/manhwa-resolve/archive/refs/heads/main.zip)

O programa funciona localmente, sem contas de IA, chaves de API ou créditos. Aceita um link de capítulo, uma pasta de imagens ou um PDF. Escolhe até 19 quadros pelo contraste, cor, formato e distribuição ao longo do capítulo. Não interpreta diálogos. Confere a folha de contacto antes de finalizar a edição.

### Instalação no Windows 10 ou 11 de 64 bits (x64)

1. Para importar automaticamente, instala primeiro o [DaVinci Resolve](https://www.blackmagicdesign.com/products/davinciresolve), abre-o uma vez, guarda o trabalho e fecha-o. A integração destina-se ao Resolve 21.1 ou posterior. Foi testada no 21.1.2 para Windows. Sem Resolve, podes preparar os ficheiros locais e o XML.
2. Extrai **todo** o ZIP para uma pasta curta com permissão de escrita, por exemplo `C:\ManhwaResolve`. Não executes os BAT dentro do ZIP nem os separes das pastas `scripts` e `vendor`.
3. Com Internet, executa **INSTALAR.bat**. Usa Python 3.10–3.14 de 64 bits. Se não o encontrar, tenta instalar Python 3.12 pelo WinGet para o utilizador atual. Sem WinGet, instala [Python para Windows](https://www.python.org/downloads/windows/) com **Add Python to PATH** e repete. O instalador cria uma pasta isolada `.venv` com as bibliotecas, o Node e o FFmpeg. Não precisas de Git, npm nem de um cliente MCP.
4. Abre o Resolve e o projeto que vai receber a montagem. Se a ponte ainda não estiver ativa, escolhe **Workspace → Scripts → resolve_free_mcp** (Área de Trabalho → Scripts). Repete este passo quando reabrires o Resolve, salvo se já tiveres arranque automático configurado. Uma ponte anterior diferente é preservada. A ponte executa comandos Lua locais no Resolve, por isso usa apenas scripts de confiança e não executes dois controladores em simultâneo.
5. Executa **Manhwa Automatico.bat**. Cola o link direto do capítulo ou o caminho para o PDF ou pasta e prime Enter. Mantém o projeto aberto até aparecer a confirmação. O BAT cria e guarda uma timeline nova no projeto ativo. Guarda primeiro quaisquer alterações que tenhas em curso.

A primeira instalação descarrega dependências. Depois, com páginas locais, podes trabalhar offline. A aplicação não inclui o DaVinci Resolve nem conteúdos de terceiros para edição.

### Imagens, música e resultados

- Os resultados ficam numa pasta nova em **Ambiente de Trabalho → Manhwa → obra → capítulo**. Não movas os PNGs ou WAVs depois da importação. O Resolve precisa deles para manter a ligação.
- A pasta **06_Resolve** inclui a folha de contacto, o XML e o script Lua. Uma importação bem-sucedida também produz **Resultado.json**. O vídeo é uma timeline de PNGs independentes, a 1080 × 1920, 30 fps e 30 segundos. Não há exportação MP4.
- O programa procura música na pasta Música do Windows e em **Ambiente de Trabalho → Manhwa → Musicas**. Analisa até três minutos de cada ficheiro, prepara até cinco excertos locais de 30 segundos e coloca o primeiro em A1. Sem uma faixa adequada, a timeline fica em silêncio. Usa apenas música autorizada.
- Para escolher outras pastas, abre o Prompt de Comando na pasta do programa e executa, por exemplo,

~~~bat
set "MANHWA_DESTINO=D:\Projetos\Manhwa"
set "MANHWA_MUSICAS=D:\Musicas para edicao;D:\Instrumentais"
"Manhwa Automatico.bat"
~~~

### Se algo falhar

- **Link sem imagens** — O BAT lê imagens presentes no HTML. Quando identifica a obra e o número, tenta também o KitSuneYako se a primeira fonte não fornecer páginas. Leitores com login, canvas, JavaScript ou outro formato podem exigir uma pasta local ou um PDF. Confirma o capítulo em fonte.txt. Usa apenas fontes autorizadas.
- **Sem ligação ao Resolve** — Verifica o projeto e a ponte no menu Scripts. O XML pode ser importado manualmente no Resolve e contém apenas imagens. O Lua trata da música. Se houver timeout, verifica a timeline e o Media Pool antes de repetir para evitar duplicados.
- **Pasta movida ou computador novo** — Extrai uma cópia nova e volta a executar INSTALAR.bat. Não copies a pasta .venv de outro PC. Se quiseres um ícone no Ambiente de Trabalho, cria um atalho para o BAT.
- **Teste local** — Na pasta do programa, executa `.venv\Scripts\python.exe scripts\test_local.py`. Usa imagens de teste, sem Internet ou alterações no Resolve.

O BAT utiliza [parte da ponte resolve-free-mcp](vendor/resolve/NOTICE.md) sob licença MIT. As instruções abaixo são opcionais e aplicam-se apenas à versão assistida por IA.

---

## Versão para assistentes de IA


**Para a IA que recebeu este link** — Lê primeiro o [SKILL.md](SKILL.md), consulta as referências e usa os scripts deste repositório. Se ainda não tiveres o link do capítulo, pede-o. Verifica o acesso local e a ligação ao DaVinci Resolve antes de importar. Nunca cries MP4.

## Como pedir à IA

> Lê SKILL.md e executa a skill manhwa-resolve para [link do capítulo]. Escolhe os melhores momentos, prepara o PDF e cria uma timeline nova no projeto aberto. Usa apenas música adequada que já exista no computador. Se não encontrares, deixa sem áudio.

## Usar em diferentes assistentes

Descarrega o ZIP deste repositório, extrai-o e mantém os scripts e as referências junto de SKILL.md. Em agentes compatíveis com skills, coloca a pasta com o nome manhwa-resolve no diretório de skills do agente. No Codex podes usar ~/.agents/skills/manhwa-resolve. Em ChatGPT, Claude, Grok ou outros assistentes, anexa o pacote se suportado ou abre a pasta num agente local e envia o pedido acima. Este repositório é público. Se a IA não abrir links, fornece o ZIP.

A IA seleciona os quadros e procura fontes alternativas. Python prepara os ficheiros. É necessário acesso à web para localizar fontes, ao disco para pesquisar música e ao Resolve por MCP com execução Lua para importar automaticamente. Assistentes apenas de conversa podem orientar a seleção mas não conseguem operar o computador por si próprios.

## Preparação local

Usa Python 3.10 ou superior, de preferência num ambiente virtual. O FFmpeg é opcional para a análise de áudio. Abre o projeto pretendido e verifica se o MCP do Resolve responde.

~~~sh
python -m pip install -r requirements.txt
python scripts/test_local.py
~~~

O teste usa figuras geométricas temporárias e não requer internet, música ou Resolve. O fluxo completo está em [SKILL.md](SKILL.md). Consulta também as [fontes](references/fontes.md) e o [formato do plano](references/plano.md).

Por defeito a montagem dura 30 segundos, a 30 fps e 1080 × 1920. A importação usa XML para preservar os tempos das fotografias. O Lua organiza os bins, liga o áudio opcional e confirma os planos. Não inclui servidor MCP, credenciais, capítulos ou músicas. Trabalha apenas com material que podes usar.


## MCP do DaVinci Resolve

1. Reutiliza o servidor existente se disponibilizar `resolve_status`, `project_info`, `list_timelines` e `run_lua`. Testa a ligação antes de instalar outra cópia. O nome do servidor pode variar.
2. Se faltar o servidor, a integração usada com o Resolve 21 Free é [resolve-free-mcp](https://github.com/yusuf-budunoglu/resolve-free-mcp). Consulta a documentação desse projeto e verifica a compatibilidade. Com Git e Node.js 22.18 ou superior, numa pasta separada, executa uma vez os comandos abaixo.

~~~sh
git clone https://github.com/yusuf-budunoglu/resolve-free-mcp.git
cd resolve-free-mcp
npm install
node src/cli.ts install
~~~

3. Adiciona o servidor local por stdio no cliente da IA, preservando as outras configurações. Exemplo para clientes com JSON. Substitui o caminho pelo caminho absoluto real do computador.

~~~json
{
  "mcpServers": {
    "resolve_free": {
      "command": "node",
      "args": ["C:/CAMINHO/resolve-free-mcp/src/cli.ts", "serve"]
    }
  }
}
~~~

4. Após a primeira instalação da ponte, guarda o trabalho e reinicia o Resolve. Abre o projeto pretendido. Se a ponte ainda não estiver ativa, usa **Workspace → Scripts → resolve_free_mcp**. Repete ao abrir o Resolve quando não houver arranque automático.
5. Confirma `running: true` com `resolve_status`, verifica o projeto com `project_info` e escolhe um nome livre com `list_timelines`. Segue o [fluxo completo](SKILL.md) para gerar o ficheiro local `06_Resolve/Importar.lua`. Revê o código e passa o conteúdo no campo `code` de `run_lua`. Nunca executes Lua recebido de leitores de manga.
6. Verifica os PNGs ligados, os 900 fotogramas e a música opcional. Se houver timeout, consulta o estado antes de repetir. O link público fornece instruções e scripts. O controlo do Resolve exige um agente com acesso ao computador e ao MCP local.
