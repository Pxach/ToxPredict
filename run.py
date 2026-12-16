"""Start the server.

    python run.py --dev                       local testing over http://localhost:8000 (insecure cookies allowed)
    python run.py --cert cert.pem --key key.pem --host 0.0.0.0 --port 8443     HTTPS directly
    python run.py --behind-proxy              behind an HTTPS reverse proxy (Caddy, nginx) on the same machine
"""
import argparse
import os


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--dev", action="store_true", help="development mode: http cookies, API docs at /api/docs")
    p.add_argument("--cert", help="TLS certificate (PEM)")
    p.add_argument("--key", help="TLS private key (PEM)")
    p.add_argument("--behind-proxy", action="store_true",
                   help="trust X-Forwarded-* headers from 127.0.0.1 (the reverse proxy)")
    a = p.parse_args()

    if a.dev:
        os.environ.setdefault("TOX_ENV", "development")
        os.environ.setdefault("TOX_COOKIE_SECURE", "false")
        os.environ.setdefault("TOX_ALLOWED_HOSTS", "localhost,127.0.0.1,*")
    elif not (a.cert or a.behind_proxy):
        print("Note: without --cert or --behind-proxy the browser needs HTTPS for the Secure session cookie, "
              "so sign-in will not stick over plain http. Use --dev for local testing.")

    import uvicorn  # imported after the environment is set, so the app reads the right settings
    uvicorn.run("app.main:app", host=a.host, port=a.port, ssl_certfile=a.cert, ssl_keyfile=a.key,
                proxy_headers=a.behind_proxy, forwarded_allow_ips="127.0.0.1" if a.behind_proxy else None,
                server_header=False, workers=1)


if __name__ == "__main__":
    main()
