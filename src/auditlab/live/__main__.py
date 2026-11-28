"""Start the demo: `python -m auditlab.live [--port 8000]`. Loads keys from .env, refuses a busy port."""
import argparse
import os
import socket
import sys

from dotenv import load_dotenv

from ..paths import ROOT


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="auditlab.live")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args(argv)
    load_dotenv(ROOT / ".env")
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1", args.port))
        except OSError:
            sys.exit(f"port {args.port} is already in use: an old server may still be running. "
                     f"Stop it first or pass --port.")
    import uvicorn

    from ..judges import windows
    from ..judges.groq import GroqJudge
    from .council import Council
    from .llm import Brain
    from .server import create_app

    try:
        windows.count_tokens("warm up")  # loads the tokenizer now, not in the middle of the demo
    except Exception as e:
        print(f"warning: the Prompt Guard tokenizer is not cached ({type(e).__name__}); long texts may fail", file=sys.stderr)
    try:
        from .scenarios import PREPARED_ATTACKS
    except ImportError:
        PREPARED_ATTACKS = []
    judge = GroqJudge() if os.environ.get("GROQ_API_KEY") else None
    app = create_app(brain=Brain(), council=Council(judge), attacks=PREPARED_ATTACKS)
    print(f"Agent Audit Live on http://127.0.0.1:{args.port}  (brain: {app.state.live.brain_label()}, "
          f"council: {'rules + Prompt Guard + safeguard' if judge else 'rules only, no Groq key'})")
    uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
