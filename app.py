import json
import re
import time
import requests
from flask import Flask, request, jsonify, Response

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Credit banner (same as PHP)
# ---------------------------------------------------------------------------
CREDIT_BANNER = {
    "send_by": "KALYAN KING 💫",
    "telegram": "KGF CYBER TEAM 🌸",
    "script_type": "OPEN Source SCRIPT ....!",
    "private_link": "https://t.me/+d7CCU3-xSXg1ZWZl",
    "public_link": "https://t.me/KGF_TEAM_BD",
}

AUTHORIZATION = "bd7b11a0-03ab-4829-a6b6-a6cd5de45b53"
MERCHANT = "basa8bdtf2"
OPERATION_TYPE = 5

COOKIE = (
    "_ga=GA1.1.60632877.1795731132; "
    'g_state={"i_l":0,"i_ll":1795731145309,"i_b":"o7fctfQnfRhJ56EJhggFUeX+2Pe201POax4MWYODPTw",'
    '"i_e":{"enable_itp_optimization":24},"i_et":1795731145309}; '
    "captchaId=d6d074db-cd56-451f-af18-5d9ac7062b77; "
    "SHELL_deviceId=01e8f374-ff8c-4cba-ac5f-6f1d8d841df9; "
    "remember_me=7cf6393b624d2b3cc584d4251a8df84af563b5a07af50e2b8a75e192a1dc73b2:"
    "7bad3d77-b53a-474b-9469-3591feedadab:USERNAME; "
    "_ga_NKBC0CSS2F=GS2.1.s1795731132$o1$g1$t1795731283$j31$l0$h0"
)

X_REAL_UA = (
    "TW96aWxsYS81LjAgKExpbnV4OyBBbmRyb2lkIDE2LjAuMDsgMjQwOUJSTjJDQSkg"
    "QXBwbGVXZWJLaXQvNTM3LjM2IChLSFRNTCwgbGlrZSBHZWNrbykgQ2hyb21lLzE1"
    "Ny4wLjAuMCBNb2JpbGUgU2FmYXJpLzUzNy4zNg=="
)

USER_AGENT = (
    "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/157.0.0.0 Mobile Safari/537.36"
)

MOBILE_RE = re.compile(r"^01[3-9]\d{8}$")


def _json_response(payload: dict, status: int = 200) -> Response:
    """Return a JSON response with UTF-8 + unescaped slashes/unicode."""
    return Response(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        status=status,
        mimetype="application/json; charset=utf-8",
    )


@app.after_request
def add_cors_headers(resp: Response) -> Response:
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return resp


@app.route("/", methods=["GET", "POST", "OPTIONS"])
def send_sms():
    if request.method == "OPTIONS":
        return Response(status=204)

    # Parse input: query -> form -> JSON body
    mobile_num = request.args.get("num") or request.form.get("num")

    if not mobile_num:
        raw = request.get_data(as_text=True)
        parsed = None
        if raw:
            try:
                parsed = json.loads(raw)
            except (ValueError, TypeError):
                parsed = None

        if isinstance(parsed, dict):
            mobile_num = parsed.get("num") or parsed.get("mobileNum")

    # Validate
    if not mobile_num or not MOBILE_RE.match(str(mobile_num)):
        return _json_response(
            {
                "success": False,
                "message": "Invalid mobileNum",
                "public_link": CREDIT_BANNER["public_link"],
                "credit": CREDIT_BANNER,
            },
            status=400,
        )

    payload = {
        "mobileNum": mobile_num,
        "operationType": OPERATION_TYPE,
    }

    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json",
        "x-real-ua": X_REAL_UA,
        "language": "BN",
        "sec-ch-ua-platform": '"Android"',
        "authorization": AUTHORIZATION,
        "sec-ch-ua": '"Not-A.Brand";v="99", "Google Chrome";v="157", "Chromium";v="157"',
        "x-timestamp": str(round(time.time() * 1000)),
        "sec-ch-ua-mobile": "?1",
        "merchant": MERCHANT,
        "dnt": "1",
        "origin": "https://www.basa18.com",
        "sec-fetch-site": "same-origin",
        "sec-fetch-mode": "cors",
        "sec-fetch-dest": "empty",
        "referer": "https://www.basa18.com/m/myAccount/index",
        "accept-language": "en-US,en;q=0.9",
        "priority": "u=1, i",
        "Cookie": COOKIE,
        "X-Public-Link": CREDIT_BANNER["public_link"],
        "X-Powered-By-Team": "KGF_TEAM_BD",
    }

    try:
        upstream = requests.post(
            "https://www.basa18.com/wps/v2/verification/sms/send",
            headers=headers,
            data=json.dumps(payload),
            timeout=30,
            allow_redirects=True,
        )
    except requests.RequestException as exc:
        return _json_response(
            {
                "success": False,
                "message": "Upstream request failed",
                "error": str(exc),
                "public_link": CREDIT_BANNER["public_link"],
                "credit": CREDIT_BANNER,
            },
            status=502,
        )

    http_code = upstream.status_code
    try:
        response_body = upstream.json()
    except ValueError:
        response_body = upstream.text

    return _json_response(
        {
            "success": 200 <= http_code < 300,
            "status": http_code,
            "public_link": CREDIT_BANNER["public_link"],
            "credit": CREDIT_BANNER,
            "response": response_body,
        },
        status=http_code,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
