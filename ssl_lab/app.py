from flask import Flask, request, render_template, make_response, session, redirect, url_for
import datetime
import threading

# =====================================================================#
#                            CẤU HÌNH ĐỒ ÁN                            #
# =====================================================================#

# MODE:
# - "http_only"      : Chỉ chạy HTTP, không redirect sang HTTPS
# - "https_only"     : Chỉ chạy HTTPS
# - "http_to_https"  : HTTP sẽ redirect sang HTTPS
MODE = "http_to_https"

# Nếu True: gửi header HSTS trên HTTPS
ENABLE_HSTS = False

# Nếu True: cookie chỉ gửi qua HTTPS
# Nếu False: cookie gửi được cả HTTP và HTTPS
SECURE_COOKIE = False

HTTPS_PORT = 4433
HTTP_PORT = 8080

CERT_FILE = "cert.pem"
KEY_FILE = "key.pem"

SECRET_KEY = "super_secret_key_cho_do_an"

# =====================================================================#
#                           APP CHÍNH                                  #
# =====================================================================#

app = Flask(__name__)
app.secret_key = SECRET_KEY

app.config["SESSION_COOKIE_SECURE"] = SECURE_COOKIE
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


def add_security_headers(response):
    """
    Chỉ thêm HSTS khi:
    - ENABLE_HSTS = True
    - đang chạy trên HTTPS
    """
    if ENABLE_HSTS and request.is_secure:
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


@app.route("/", methods=["GET"])
def home():
    if session.get("logged_in"):
        return redirect(url_for("dashboard"))

    response = make_response(render_template("index.html"))
    return add_security_headers(response)


@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()

    time_now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_data = f"[{time_now}] Nạn nhân đăng nhập -> Username: {username} | Password: {password}\n"

    with open("hacked_data.txt", "a", encoding="utf-8") as file:
        file.write(log_data)

    print(f"\n[!] BẮT ĐƯỢC MẬT KHẨU: {username} / {password} (Đã lưu vào hacked_data.txt)")

    if password == "123456":
        session["logged_in"] = True
        session["username"] = username
        return redirect(url_for("dashboard"))

    return "<h3 style='color:red;'>Sai mật khẩu! Hãy thử lại với pass là 123456.</h3>"


@app.route("/dashboard", methods=["GET"])
def dashboard():
    if not session.get("logged_in"):
        return redirect(url_for("home"))

    user = session.get("username", "Admin")
    response = make_response(render_template("dashboard.html", username=user))
    return add_security_headers(response)


@app.route("/logout", methods=["GET"])
def logout():
    session.clear()
    return redirect(url_for("home"))


# =====================================================================#
#                    APP REDIRECT HTTP -> HTTPS                        #
# =====================================================================#

redirect_app = Flask("redirect_app")


@redirect_app.route("/", defaults={"path": ""})
@redirect_app.route("/<path:path>")
def redirect_to_https(path):
    """
    Chuyển toàn bộ HTTP sang HTTPS.
    Dùng cho mode: http_to_https
    """
    host = request.host.split(":")[0]
    query_string = request.query_string.decode("utf-8")

    https_url = f"https://{host}:{HTTPS_PORT}/{path}"
    if query_string:
        https_url = f"{https_url}?{query_string}"

    return redirect(https_url, code=301)


def run_http_redirect():
    redirect_app.run(host="0.0.0.0", port=HTTP_PORT, debug=False, use_reloader=False)


# =====================================================================#
#                       HÀM KHỞI ĐỘNG SERVER                           #
# =====================================================================#

def print_banner():
    print("=" * 70)
    print("               KHỞI ĐỘNG WEB LAB SSL STRIPPING")
    print("=" * 70)
    print(f"MODE          : {MODE}")
    print(f"HSTS          : {'BẬT ✓' if ENABLE_HSTS else 'TẮT ✗'}")
    print(f"SECURE COOKIE : {'BẬT ✓' if SECURE_COOKIE else 'TẮT ✗'}")
    print("-" * 70)

    if MODE == "http_only":
        print(f"[HTTP ] http://0.0.0.0:{HTTP_PORT}")
        print("       → Chỉ chạy HTTP, không redirect")
    elif MODE == "https_only":
        print(f"[HTTPS] https://0.0.0.0:{HTTPS_PORT}")
        print("       → Chỉ chạy HTTPS")
    elif MODE == "http_to_https":
        print(f"[HTTP ] http://0.0.0.0:{HTTP_PORT}")
        print(f"[HTTPS] https://0.0.0.0:{HTTPS_PORT}")
        print("       → HTTP sẽ redirect sang HTTPS")
    else:
        print("LỖI: MODE không hợp lệ. Dùng một trong: http_only, https_only, http_to_https")
    print("=" * 70)


if __name__ == "__main__":
    print_banner()

    if MODE == "http_only":
        app.run(host="0.0.0.0", port=HTTP_PORT, debug=False)

    elif MODE == "https_only":
        app.run(
            host="0.0.0.0",
            port=HTTPS_PORT,
            debug=False,
            ssl_context=(CERT_FILE, KEY_FILE)
        )

    elif MODE == "http_to_https":
        http_thread = threading.Thread(target=run_http_redirect, daemon=True)
        http_thread.start()

        app.run(
            host="0.0.0.0",
            port=HTTPS_PORT,
            debug=False,
            ssl_context=(CERT_FILE, KEY_FILE)
        )

    else:
        raise ValueError("MODE phải là: 'http_only', 'https_only', hoặc 'http_to_https'")