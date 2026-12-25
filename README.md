# Digital Nurse

A bedside assistant for hospital patients. The patient presses one of five buttons, asks a question out loud, and gets a short answer on screen and by voice. The nursing station sees which bed pressed what.

![Simulated demo: the bedside screen on the left, the nursing station on the right](docs/media/demo.gif)

*Recorded in simulation: on-screen buttons, typed questions, scripted answers, made-up patients. No hardware or cloud services were used. [MP4 version](docs/media/demo.mp4).*

## The five buttons

| Button | GPIO (BCM) | For |
|---|---|---|
| Chat | 2 | Company and general questions |
| Pain | 4 | Pain; flagged first at the nursing station |
| Drink | 3 | Asking for a drink |
| Schedule | 17 | Meals and the doctor's visit |
| Directions | 19 | Finding places in the building |

Press a button to start a conversation and press it again to end it.

| Waiting | Directions | Pain |
|---|---|---|
| ![Idle screen](docs/media/screen-idle.png) | ![Directions answer](docs/media/screen-directions.png) | ![Pain screen](docs/media/screen-pain.png) |

## How it works

```mermaid
flowchart LR
  B[5 buttons] --> C[Controller]
  M[Microphone] --> STT[Google Speech-to-Text] --> C
  C <--> LLM[OpenAI or scripted answers]
  C --> S[Patient screen in a browser]
  C --> TTS[Google Text-to-Speech] --> Sp[Speaker]
  C -- MQTT button/pressed --> N[Nurse Panel]
```

The nursing station lives in its own repository, [Nurse-Panel](https://github.com/evernerve/Nurse-Panel).

## Try it without hardware

Needs Python 3.10 or newer.

```sh
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python -m digital_nurse --simulate
```

Open <http://127.0.0.1:5000>, click a button and type a question such as "Where is the cafeteria?".

To see the requests arrive at a nursing station, run an MQTT broker such as [Mosquitto](https://mosquitto.org), start Nurse-Panel with `--broker 127.0.0.1`, and add `--broker 127.0.0.1 --bed 3` to the command above.

Without `OPENAI_API_KEY` the answers come from [`ward.json`](digital_nurse/ward.json) by keyword matching. This is not a language model. With the key set, questions go to the OpenAI API (`OPENAI_MODEL` defaults to `gpt-5.6-luna`).

## On a Raspberry Pi

1. Wire each button between its GPIO pin and ground.
2. `sudo apt install portaudio19-dev`, then `pip install -r requirements-pi.txt`.
3. Set `OPENAI_API_KEY`, `GOOGLE_APPLICATION_CREDENTIALS` (a service account file kept outside the repository) and, for the nursing station, `MQTT_BROKER` and `BED`.
4. `python -m digital_nurse`, then open the screen in Chromium: `chromium --kiosk http://127.0.0.1:5000`.

## Tests

```sh
pip install pytest && python -m pytest
```

The tests cover the button logic, answers, web endpoints and the voice loop with stand-ins for the microphone and the cloud services.

## Status

The first version was a team prototype built in March 2024; a related team repository is [CareA](https://github.com/AndreeaLupu2000/CareA). It was restored in December 2026:

- One program replaces the separate scripts, with the screen served as a web page instead of a Tkinter window.
- The unfinished placeholder scripts (food, drink, call nurse, emergency) were replaced by the five buttons above.
- The ward answers moved from prompt strings into `ward.json`.
- The retired `gpt-3.5-turbo` model was replaced.
- Hard-coded paths were removed.

**Not yet verified after the restoration:** running on a Raspberry Pi, the physical buttons, the microphone and speaker, and live calls to OpenAI and Google.

## Limitations

This is a prototype, not a medical device. It has no authentication, sends audio and text to third-party services when configured to, and must not be used with real patients. Use it only with made-up data.
