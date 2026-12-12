# GestureSlides · Hands-free presentations

[![Ler em português (PT-BR)](docs/readme-pt-br.svg)](README.pt-BR.md)

Control a slide deck with swipes, point at a number and annotate it with a pinch. The built-in presentation uses a fictional reconciliation to explain a **R$ 20 difference** between an expected R$ 520 and a R$ 500 payment.

![Replay of a slide change, pointer movement and a mark on the reconciliation slide](docs/demo.gif)

## Run the replay without a camera

Open PowerShell in the repository root with Python 3.12 available as `python`. The first installation downloads the dependencies. The replay uses synthetic timestamps and coordinates and runs locally.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m gesture_slides demo --sem-janela
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m gesture_slides demo
```

## Check the annotated page

The [recorded sequence](dados/exemplo/sessao.jsonl) follows **1 → 2 → 3 → 2**. The red mark belongs to page 2, survives the trip to page 3 and disappears only after the clear gesture. The clock shows six active seconds because the eight-second replay includes two seconds on pause.

![Page 2 showing the expected amount, payment, difference and annotation](docs/tela.png)

- `saida/anotacao-2.png` · Slide snapshot before clearing the mark.
- `saida/sessao.json` · Compare with the [reference](dados/esperados/sessao.json). Expect one stroke, one clear and zero strokes visible at the end.

## Present with gestures

| Movement | Response |
|---|---|
| Open palm, horizontal swipe | Move at least 30% of the width within 500 ms. Right advances and left goes back. Return to the center for 250 ms before the next swipe. |
| Index finger | Move the pointer to highlight a figure. |
| Pinch | Close to start a stroke and open to finish it. |
| Fist held for 800 ms | Clear the current page’s annotations. |

The internal viewer also provides pause, navigation and clear buttons. The [session logic](gesture_slides/sessao.py) keeps the strokes per page in memory. Edit [padroes.json](perfis/padroes.json) to change the shortcut mapping or the four gesture modes. Assign a distinct pose to each mode.

## Optional camera control

Install the camera dependencies and download the MediaPipe Hand Landmarker model once. The application reads the local file `modelos/mao.task`. Change `--camera 0` if the desired device has another index.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-camera.txt
New-Item -ItemType Directory -Path modelos -Force | Out-Null
Invoke-WebRequest -Uri 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task' -OutFile 'modelos/mao.task'
.\.venv\Scripts\python.exe -m gesture_slides calibrar --camera 0
.\.venv\Scripts\python.exe -m gesture_slides apresentar --perfil interno --camera 0
.\.venv\Scripts\python.exe -m gesture_slides perfis
```

Point at the four corners in order. At each corner, wait for **10/10** readings, then press Space. Calibration saves the hand and movement bounds in `local/calibracao.json`. Press Esc with the window focused to exit.

### Windows presentation profiles

The default `interno` profile keeps all interactions inside the application. To send keys to an external presentation, use the camera command with a different profile and `--enviar-teclas`. After confirming the dialog, focus the full-screen presentation on your primary monitor within five seconds. Start at slide 1.

| Profile | Next | Previous |
|---|---|---|
| `powerpoint` | Right arrow | Left arrow |
| `navegador` | Right arrow | Left arrow |
| `pdf` | Page Down | Page Up |

The [overlay](gesture_slides/externo.py) tracks pages from gestures and pauses when the target loses focus. Use **F6/F7** to correct the page counter, **F9** to pause or resume and **F8** to exit. Use single-page view for PDFs. Check keyboard behavior in your chosen viewer before presenting.

## Validation

The [tests](tests/test_slides.py) check annotation persistence, shortcut mappings, diagonal motion and loss of focus with a simulated destination. Add `--midia --sem-janela` to `demo` to regenerate the images. Live camera tracking and external applications need separate checks on the presentation machine.

---

[**Developer Christian Sousa**](https://christiansousa.dev)
