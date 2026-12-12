# GestureSlides · Apresentações com as mãos

[![Read in English](docs/readme-en.svg)](README.md)

Controle os slides com movimentos da mão, aponte para um valor e anote com a pinça. A apresentação interna usa uma conciliação fictícia para explicar a **diferença de R$ 20** entre o valor esperado de R$ 520 e um pagamento de R$ 500.

![Reprodução de troca de slide, movimento do ponteiro e anotação na conciliação](docs/demo.gif)

## Executar a reprodução sem câmera

Abra o PowerShell na raiz do repositório com Python 3.12 disponível como `python`. A primeira instalação baixa as dependências. A reprodução usa tempos e coordenadas sintéticas e roda localmente.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m gesture_slides demo --sem-janela
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m gesture_slides demo
```

## Conferir a página anotada

A [sequência de exemplo](dados/exemplo/sessao.jsonl) percorre **1 → 2 → 3 → 2**. A anotação pertence à página 2, persiste durante a visita à página 3 e desaparece apenas após o gesto de limpeza. O relógio marca seis segundos de atividade porque a reprodução de oito segundos inclui dois de pausa.

![Página 2 com valor esperado, pagamento, diferença e anotação](docs/tela.png)

- `saida/anotacao-2.png` · Captura do slide antes da limpeza.
- `saida/sessao.json` · Compare com o [gabarito](dados/esperados/sessao.json). Espere um traço, uma limpeza e nenhum traço visível no fim.

## Apresentar com gestos

| Movimento | Resposta |
|---|---|
| Palma aberta, movimento horizontal | Percorra pelo menos 30% da largura em até 500 ms. À direita avança e à esquerda volta. Retorne ao centro por 250 ms antes da próxima troca. |
| Indicador | Mover o ponteiro para destacar um valor. |
| Pinça | Fechar para iniciar um traço e abrir para terminar. |
| Punho fechado por 800 ms | Apagar as anotações da página atual. |

O visualizador interno também tem botões para pausar, navegar e limpar. A [lógica da sessão](gesture_slides/sessao.py) mantém os traços por página em memória. Edite [padroes.json](perfis/padroes.json) para alterar os atalhos ou os quatro modos de gesto. Use poses diferentes para cada modo.

## Controle opcional por câmera

Instale os pacotes da câmera e baixe uma vez o modelo Hand Landmarker do MediaPipe. O aplicativo lê o arquivo local `modelos/mao.task`. Troque `--camera 0` se o dispositivo desejado usar outro índice.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-camera.txt
New-Item -ItemType Directory -Path modelos -Force | Out-Null
Invoke-WebRequest -Uri 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task' -OutFile 'modelos/mao.task'
.\.venv\Scripts\python.exe -m gesture_slides calibrar --camera 0
.\.venv\Scripts\python.exe -m gesture_slides apresentar --perfil interno --camera 0
.\.venv\Scripts\python.exe -m gesture_slides perfis
```

Aponte para os quatro cantos na ordem indicada. Em cada canto, espere **10/10** leituras e pressione Espaço. A calibração salva a mão e os limites de movimento em `local/calibracao.json`. Pressione Esc com a janela em foco para sair.

### Perfis de apresentação no Windows

O perfil padrão `interno` mantém as ações dentro do aplicativo. Para enviar teclas a uma apresentação externa, use o comando da câmera com outro perfil e `--enviar-teclas`. Após confirmar na janela, ative a apresentação em tela cheia no monitor principal em até cinco segundos. Comece no slide 1.

| Perfil | Avançar | Voltar |
|---|---|---|
| `powerpoint` | Seta direita | Seta esquerda |
| `navegador` | Seta direita | Seta esquerda |
| `pdf` | Page Down | Page Up |

A [sobreposição](gesture_slides/externo.py) estima a página pelos gestos e pausa se a janela de destino perder o foco. Use **F6/F7** para corrigir o contador, **F9** para pausar ou retomar e **F8** para sair. Em PDFs, use a visualização de página única. Confira os atalhos no visualizador escolhido antes da apresentação.

## Validação

Os [testes](tests/test_slides.py) conferem persistência das anotações, mapeamento de atalhos, movimento diagonal e perda de foco com destino simulado. Acrescente `--midia --sem-janela` a `demo` para recriar as imagens. Câmera física e aplicativos externos precisam de validação separada na máquina de apresentação.

---

[**Desenvolvedor Christian Sousa**](https://christiansousa.dev)
