from flask import Flask, request, render_template, make_response, session, redirect, url_for
import datetime
import threading

app = Flask(__name__)

app.secret_key = 'super_secret_key_cho_do_an'

# =====================================================================#
#                            CẤU HÌNH ĐỒ ÁN                            #
# =====================================================================#

# Nếu True: Cookie chỉ được gửi qua HTTPS. Nếu False: Cookie gửi được qua cả HTTP.
ENABLE_HSTS = False 

# Demo: Khi bị SSL Stripping (ép xuống HTTP), nếu cờ này là False, Cookie sẽ bị lộ!
SECURE_COOKIE = False 

app.config['SESSION_COOKIE_SECURE'] = SECURE_COOKIE
app.config['SESSION_COOKIE_HTTPONLY'] = True

@app.route('/', methods=['GET'])
def home():
    if 'logged_in' in session:
        return redirect(url_for('dashboard'))
        
    response = make_response(render_template('index.html'))
    if ENABLE_HSTS:
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    
    # 1. TÍNH NĂNG GHI LOG RA FILE TEXT
    time_now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_data = f"[{time_now}] Nạn nhân đăng nhập -> Username: {username} | Password: {password}\n"
    
    with open("hacked_data.txt", "a", encoding="utf-8") as file:
        file.write(log_data)
        
    print(f"\n[!] BẮT ĐƯỢC MẬT KHẨU: {username} / {password} (Đã lưu vào hacked_data.txt)")

    # 2. TẠO SESSION (Phiên đăng nhập)
    if password == '123456':
        session['logged_in'] = True
        session['username'] = username
        return redirect(url_for('dashboard'))
    else:
        return "<h3 style='color:red;'>Sai mật khẩu! Hãy thử lại với pass là 123456.</h3>"

@app.route('/dashboard')
def dashboard():
    if 'logged_in' not in session:
        return redirect(url_for('home'))
        
    user = session.get('username', 'Admin')
    response = make_response(render_template('dashboard.html', username=user))
    
    if ENABLE_HSTS:
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        
    return response

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))


# =====================================================================#
#              HTTP -> HTTPS REDIRECT SERVER                            #
# =====================================================================#
redirect_app = Flask(__name__)

@redirect_app.route('/', defaults={'path': ''})
@redirect_app.route('/<path:path>')
def redirect_to_https(path):
    """Chuyển hướng tất cả HTTP sang HTTPS (đây là chỗ attacker sẽ strip SSL)"""
    host = request.host.split(':')[0]
    url = f"https://{host}:4433/{path}"
    return redirect(url, code=301)

def run_http_redirect():
    """Chạy server HTTP trên port 80 để redirect sang HTTPS"""
    redirect_app.run(host='0.0.0.0', port=80, debug=False)

if __name__ == '__main__':
    print("="*60)
    print("  KHỞI ĐỘNG MÁY CHỦ VICTIM (SSL Stripping Lab)")
    print("="*60)
    print(f"  HSTS: {'BẬT ✓' if ENABLE_HSTS else 'TẮT ✗ (Dễ bị SSL Stripping!)'}")
    print(f"  Secure Cookie: {'BẬT ✓ (An toàn)' if SECURE_COOKIE else 'TẮT ✗ (Dễ bị Session Hijacking!)'}")
    print("-"*60)
    print("  [HTTP]  http://0.0.0.0:80   → Redirect sang HTTPS")
    print("  [HTTPS] https://0.0.0.0:4433 → Server chính")
    print("="*60)

    # Chạy HTTP redirect server trên thread riêng
    http_thread = threading.Thread(target=run_http_redirect, daemon=True)
    http_thread.start()

    # Chạy HTTPS server chính với cert đã tạo
    app.run(host='0.0.0.0', port=4433, ssl_context=('cert.pem', 'key.pem'))