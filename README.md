# Manhwa Resolve

Transforma um link de capítulo numa pasta de trabalho com PDF, PNGs originais, recortes e uma timeline de fotografias editáveis no DaVinci Resolve. Cada imagem pode ser movida, prolongada ou substituída. Não produz MP4.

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
