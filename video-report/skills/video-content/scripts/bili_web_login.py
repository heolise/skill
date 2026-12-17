# /// script
# requires-python = ">=3.10"
# dependencies = ["requests>=2.32,<3", "qrcode[pil]>=7.4,<9"]
# ///

"""Complete Bilibili's web QR login and save a verified session for bili."""

import argparse
from http.cookies import SimpleCookie
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
import time
from urllib.parse import parse_qs, urljoin, urlsplit

import qrcode
import requests

QR_ENDPOINT = "https://passport.bilibili.com/x/passport-login/web/qrcode/"
NAV_ENDPOINT = "https://api.bilibili.com/x/web-interface/nav"
CREDENTIAL_PATH = Path.home() / ".bilibili-cli" / "credential.json"
ALLOWED_HOSTS = {"passport.bilibili.com", "passport.biligame.com", "www.bilibili.com", "biligame.com", "www.biligame.com"}
AUTH_COOKIES = ("SESSDATA", "bili_jct", "DedeUserID")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130.0.0.0 Safari/537.36",
    "Referer": "https://www.bilibili.com/",
}


def read_cookies(response, values):
    for line in response.raw.headers.getlist("Set-Cookie"):
        parsed = SimpleCookie(line)
        for name in AUTH_COOKIES:
            if name in parsed and parsed[name].value:
                values[name] = parsed[name].value


def save_cli_session(values, refresh_token):
    """Write the separate CLI's credential file atomically after verification."""
    document = {
        "sessdata": values["SESSDATA"],
        "bili_jct": values.get("bili_jct", ""),
        "dedeuserid": values.get("DedeUserID", ""),
        "ac_time_value": refresh_token or "",
        "saved_at": time.time(),
    }
    CREDENTIAL_PATH.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temporary = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CREDENTIAL_PATH.parent, delete=False) as output:
            temporary = Path(output.name)
            json.dump(document, output, indent=2)
            output.write("\n")
        temporary.replace(CREDENTIAL_PATH)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def complete_login(session, response, result):
    values = {}
    read_cookies(response, values)
    url = result.get("url", "")
    query = parse_qs(urlsplit(url).query)
    for name in AUTH_COOKIES:
        if name not in values and query.get(name):
            values[name] = query[name][0]

    # Some responses carry the browser login ticket instead of credentials.
    for _ in range(5):
        if values.get("SESSDATA") or not url:
            break
        parsed = urlsplit(url)
        if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS or parsed.username:
            raise RuntimeError("Unexpected Bilibili login redirect")
        response = session.get(url, timeout=10, allow_redirects=False)
        read_cookies(response, values)
        location = response.headers.get("Location")
        url = urljoin(url, location) if response.is_redirect and location else ""

    if not values.get("SESSDATA"):
        raise RuntimeError("The confirmed QR session did not contain SESSDATA")

    nav = session.get(NAV_ENDPOINT, cookies=values, timeout=10, allow_redirects=False).json()
    if nav.get("code") != 0 or not (nav.get("data") or {}).get("isLogin"):
        raise RuntimeError(f"Bilibili did not validate the new session (code {nav.get('code')})")

    save_cli_session(values, result.get("refresh_token"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qr-image", type=Path, required=True)
    args = parser.parse_args()
    try:
        with requests.Session() as session:
            session.headers.update(HEADERS)
            start = session.get(QR_ENDPOINT + "generate", timeout=10).json()
            if start.get("code") != 0:
                raise RuntimeError(f"Could not generate the QR code (code {start.get('code')})")
            qr = start["data"]
            qrcode.make(qr["url"]).save(args.qr_image)
            print("QR_READY", flush=True)
            deadline = time.monotonic() + 180
            scanned = False
            while time.monotonic() < deadline:
                response = session.get(QR_ENDPOINT + "poll", params={"qrcode_key": qr["qrcode_key"]}, timeout=10)
                body = response.json()
                if body.get("code") != 0:
                    raise RuntimeError(f"QR polling failed (code {body.get('code')})")
                result = body["data"]
                state = result.get("code")
                if state == 0:
                    complete_login(session, response, result)
                    print("AUTHENTICATED", flush=True)
                    return 0
                if state == 86038:
                    break
                if state == 86090 and not scanned:
                    print("WAITING_FOR_PHONE_CONFIRMATION", flush=True)
                    scanned = True
                if state not in (86101, 86090):
                    raise RuntimeError(f"Unexpected QR status (code {state})")
                time.sleep(2)
            raise RuntimeError("The QR code has expired")
    except (OSError, KeyError, ValueError, requests.RequestException) as error:
        print(f"Login failed ({type(error).__name__})", flush=True)
        return 1
    except RuntimeError as error:
        print(str(error), flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
