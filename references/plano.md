# Plano de montagem

O exemplo mínimo serve para testar o formato. Substituir todos os dados pelos reais e distribuir os 900 fotogramas pelos planos escolhidos. Cada segundo corresponde a 30 fotogramas.

~~~json
{
  "project": "Nome exato do projeto aberto",
  "title": "Nome da obra",
  "chapter": "Capitulo 09",
  "timeline": "Manhwa_Obra_CAP09_PNG_V1",
  "shots": [
    {"id": 5, "label": "Ameaca", "frames": 300},
    {"id": 8, "label": "Encontro", "box": [20, 45, 760, 1040], "frames": 300},
    {"id": 14, "label": "Decisao", "frames": 300}
  ]
}
~~~

id identifica o número no nome do candidato. box é opcional e usa esquerda, topo, direita e fundo em píxeis relativos ao candidato. Direita e fundo são exclusivos. Omitir box para manter a imagem toda. O nome de cada PNG começa com a ordem narrativa e termina com o rótulo. Os originais não são modificados.

A análise local usa os primeiros três minutos de cada ficheiro, estima BPM por autocorrelação e procura uma subida de energia com graves perto do segundo 13 do excerto. O andamento pode ser estimado a metade ou ao dobro. A pontuação não determina o género nem os direitos de utilização. Só incluir pastas ou ficheiros de música adequados. O programa guarda até cinco WAV de 30 segundos, coloca o primeiro em A1 e mantém os outros no Media Pool. Para silêncio, omitir --music. O FFmpeg é usado exclusivamente para áudio.

O XML e o Lua gerados contêm caminhos absolutos do computador onde a montagem foi preparada. Gerar de novo se mudares de máquina. A estrutura do Media Pool é Manhwa / Obra / Capítulo / Versão / Originais, Recortes, Verticais, Musicas e Timelines.
