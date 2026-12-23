# Contributing to sarvam-voice-agent

Thanks for helping. This is a voice agent for Indian languages, built on Sarvam AI and LiveKit. I read every issue and pull request myself.

**Not sure where to start?** Open an issue and tell me what you want to change. For anything bigger than a small fix, please do that before you write code, so your time isn't wasted.

## Set it up

Follow the Quick start in the [README](README.md). You need Python 3.10 or newer, a Sarvam API key and a free LiveKit Cloud project.

## Test a change

There is no automated test suite yet.

- **Dashboard or server:** run `python server.py`, open `http://localhost:8080`, save a change and check that `config.json` updated.
- **Voice, prompt or model:** open `http://localhost:8080/talk` and have a short conversation. Say which languages you tried.
- **No LiveKit project?** `python agent.py console` talks to the agent in your terminal. It still needs the Sarvam key.

Your own dashboard changes are saved into `config.json`, which is tracked by git. Leave that file out of your commit unless you mean to change the defaults.

## How the code is laid out

- `agent.py`: the voice agent (speech to text, model, text to speech)
- `server.py`: starts the agent, serves the two pages, hands out LiveKit tokens
- `static/`: the dashboard and the talk page
- `config.json`: prompt, greeting, voice, languages and model

Never put tokens, keys, `.env` files or real member data in an issue or pull request. For security problems, see [SECURITY.md](SECURITY.md).

## Send a pull request

1. Fork this repo and make a branch: `git checkout -b short-name-of-the-change`.
2. Keep it to one change. Two fixes are easier to review as two pull requests.
3. Run the checks above and say in the pull request what you ran and what you saw.
4. Update the README if a command, setting or default changes.

If you used an AI tool, that's fine. Please read and test the result yourself first, because I'll ask you about it.

By contributing, you agree that your work is released under this project's [MIT license](LICENSE).
