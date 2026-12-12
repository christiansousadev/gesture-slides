# GestureSlides · Apresentações com as mãos

A câmera funciona como um controle para ir e voltar nos slides, destacar números e anotar uma página. A reprodução incluída demonstra a conciliação de um lançamento com diferença de R$ 20.

![Demonstração sintética](docs/demo.gif)

## Rodar a demonstração

Com Python 3.12 e PowerShell, abra esta pasta. A demonstração funciona com os dados sintéticos versionados e dispensa webcam. O preparo inicial baixa dependências.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m gesture_slides demo --sem-janela
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m gesture_slides demo
```

O caminho esperado em `saida/sessao.json` é **1 → 2 → 3 → 2**. Uma linha aparece no slide 2, sobrevive à visita ao slide 3 e é apagada no retorno. O cronômetro exclui dois segundos de pausa e fecha em seis segundos. Acrescente `--midia --sem-janela` ao demo para gerar as mídias.

## Apresentar

- Mova a palma do centro para a direita ou esquerda em até 500 ms, atravessando 30% da área. Volte ao centro e mantenha a mão ali por 250 ms antes de mudar de novo.
- Aponte com o indicador. A pinça inicia o desenho, abrir a mão conclui o traço. Um punho fechado por 800 ms apaga os traços da página atual.
- A barra superior permite pausar, corrigir a página e apagar. As anotações pertencem à sessão atual e as cópias PNG ficam em `saida/`.
- A máquina de estados em `gesture_slides/sessao.py` interpreta a sequência em `dados/exemplo/sessao.jsonl`. Edite `perfis/padroes.json` para associar atalhos e alterar as poses. Use valores distintos para os quatro modos.

## Câmera opcional

Instale as dependências adicionais e guarde o modelo oficial do MediaPipe em `modelos/mao.task` dentro da pasta do projeto. Os comandos abaixo fazem o download uma vez. A captura e a interpretação ocorrem no computador.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-camera.txt
New-Item -ItemType Directory -Path modelos -Force | Out-Null
Invoke-WebRequest -Uri 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task' -OutFile 'modelos/mao.task'
.\.venv\Scripts\python.exe -m gesture_slides calibrar --camera 0
.\.venv\Scripts\python.exe -m gesture_slides apresentar --perfil interno --camera 0
.\.venv\Scripts\python.exe -m gesture_slides perfis
```

Aponte para os cantos indicados, com a mão dominante, e confirme cada um com Espaço após dez leituras. Esc sai com a janela em foco. Para PowerPoint, PDF ou navegador no Windows, selecione um perfil externo e adicione `--enviar-teclas`. Após confirmar, abra a apresentação em tela cheia no monitor principal dentro de cinco segundos. A janela que receber o foco nesse prazo será o destino. O envio bloqueia ao perder o foco. Pressione F8 para encerrar a sobreposição.

| Perfil | Avançar | Voltar |
|---|---|---|
| powerpoint | Direita | Esquerda |
| navegador | Direita | Esquerda |
| pdf | Page Down | Page Up |

Teste o visualizador em páginas individuais. O modo externo projeta os traços sobre a tela do aplicativo, guarda o número da página com base nos gestos e pressupõe o início na página 1. A execução automatizada usa o visualizador interno e um destino simulado.

## Verificação e limites

Os testes usam o relógio da sequência sintética. Os resultados de referência são determinísticos. Luz, enquadramento e resolução da câmera afetam o uso ao vivo. A validação automatizada cobre os dados simulados e preserva o controle do computador. A sessão com câmera e os atalhos reais precisam ser conferidos no equipamento de destino.

[Captura da interface](docs/tela.png) · [Exemplos de entrada](dados/exemplo) · [Resultados esperados](dados/esperados)
