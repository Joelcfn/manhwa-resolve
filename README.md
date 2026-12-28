# Manhwa Resolve

Transforma um link de capítulo numa pasta de trabalho com PDF, PNGs originais, recortes e uma timeline de fotografias editáveis no DaVinci Resolve. Cada imagem pode ser movida, prolongada ou substituída. Não produz MP4.

## Como pedir à IA

> Lê SKILL.md e executa a skill manhwa-resolve para [link do capítulo]. Escolhe os melhores momentos, prepara o PDF e cria uma timeline nova no projeto aberto. Usa apenas música adequada que já exista no computador. Se não encontrares, deixa sem áudio.

## Usar em diferentes assistentes

Descarrega o ZIP deste repositório, extrai-o e mantém os scripts e as referências junto de SKILL.md. Em agentes compatíveis com skills, coloca a pasta com o nome manhwa-resolve no diretório de skills do agente. No Codex podes usar ~/.agents/skills/manhwa-resolve. Em ChatGPT, Claude, Grok ou outros assistentes, anexa o pacote se suportado ou abre a pasta num agente local e envia o pedido acima. Um repositório privado exige acesso autorizado ou uma cópia local.

A IA seleciona os quadros e procura fontes alternativas. Python prepara os ficheiros. É necessário acesso à web para localizar fontes, ao disco para pesquisar música e ao Resolve por MCP com execução Lua para importar automaticamente. Assistentes apenas de conversa podem orientar a seleção mas não conseguem operar o computador por si próprios.

## Preparação local

Usa Python 3.10 ou superior, de preferência num ambiente virtual. O FFmpeg é opcional para a análise de áudio. Abre o projeto pretendido e verifica se o MCP do Resolve responde.

~~~sh
python -m pip install -r requirements.txt
python scripts/test_local.py
~~~

O teste usa figuras geométricas temporárias e não requer internet, música ou Resolve. O fluxo completo está em [SKILL.md](SKILL.md). Consulta também as [fontes](references/fontes.md) e o [formato do plano](references/plano.md).

Por defeito a montagem dura 30 segundos, a 30 fps e 1080 × 1920. A importação usa XML para preservar os tempos das fotografias. O Lua organiza os bins, liga o áudio opcional e confirma os planos. Não inclui servidor MCP, credenciais, capítulos ou músicas. Trabalha apenas com material que podes usar.
