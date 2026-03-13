from flask import Flask, redirect, session
from authlib.integrations.flask_client import OAuth
import json, os

app = Flask(__name__)
app.secret_key = "InFoTaCt@2026#ZeroTrust$IAM"
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = False
app.config['SESSION_COOKIE_HTTPONLY'] = True

oauth = OAuth(app)
keycloak = oauth.register(
    name="keycloak",
    client_id="infotact-client",
    client_secret="9EhLRYkoVA5XYBv2D734zuaF7pAAFLEg",
    server_metadata_url="http://localhost:8080/realms/infotact/.well-known/openid-configuration",
    client_kwargs={"scope": "openid email profile"},
    authorize_params={"kc_idp_hint": ""}
)

@app.route("/")
def home():
    user = session.get("user")
    if user:
        claims = json.dumps(user, indent=2)
        return f"""<html><body style='font-family:Arial;padding:30px;background:#1a1a2e;color:#eee'>
        <h1 style='color:#00d4ff'>Infotact Solutions - Zero Trust Portal</h1>
        <h2 style='color:#00ff88'>Welcome, {user.get('name','User')}!</h2>
        <p>Email: {user.get('email','')}</p>
        <h3 style='color:#ffaa00'>JWT Claims (decoded token):</h3>
        <pre style='background:#0f0f23;padding:20px;border-radius:8px;color:#00ff88'>{claims}</pre>
        <a href='/logout' style='color:#ff6b6b'>Logout</a>
        </body></html>"""
    return """<html><body style='font-family:Arial;padding:30px;background:#1a1a2e;color:#eee;text-align:center'>
    <h1 style='color:#00d4ff'>Infotact Solutions</h1>
    <h2>Zero Trust Identity Portal</h2>
    <p>Powered by Keycloak SSO</p>
    <a href='/login' style='background:#00d4ff;color:#000;padding:12px 30px;border-radius:5px;text-decoration:none;font-weight:bold'>Login with Keycloak</a>
    </body></html>"""

@app.route("/login")
def login():
    session.clear()
    return keycloak.authorize_redirect(
        redirect_uri="http://localhost:5000/callback",
        _external=True
    )

@app.route("/callback")
def callback():
    try:
        token = keycloak.authorize_access_token()
        session["user"] = token.get("userinfo")
        return redirect("/")
    except Exception as e:
        session.clear()
        return redirect("/")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("http://localhost:8080/realms/infotact/protocol/openid-connect/logout?redirect_uri=http://localhost:5000")

if __name__ == "__main__":
    app.run(port=5000, debug=True)
