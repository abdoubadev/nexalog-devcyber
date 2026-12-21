
import os
import sys
import secrets
import getpass
import hmac
import logging
from pathlib import Path
from contextlib import contextmanager, closing

import psycopg2
from psycopg2.extras import RealDictCursor
from flask import (
    Flask, request, session, redirect, url_for,
    render_template_string, abort
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.middleware.proxy_fix import ProxyFix

logging.basicConfig(level=logging.INFO)

app = Flask(__name__)
app.secret_key = Path("/etc/nexatrack/secret-key").read_text().strip()
app.config.update(
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    MAX_CONTENT_LENGTH=65536
)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)

@contextmanager
def db():
    with closing(psycopg2.connect(
        host="10.10.50.10",
        dbname="nexatrack",
        user="nexatrack_app",
        password=Path("/etc/nexatrack/db-password").read_text(),
        sslmode="require",
        connect_timeout=5
    )) as conn:
        with conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
            yield cur

@app.context_processor
def csrf_context():
    return {"csrf": lambda: session.setdefault(
        "csrf", secrets.token_urlsafe(24)
    )}

@app.before_request
def security():
    if request.method == "POST":
        token = session.get("csrf", "")
        if not token or not hmac.compare_digest(
            token, request.form.get("csrf", "")
        ):
            abort(400)
    if request.endpoint not in ("login", "health") and not session.get("uid"):
        return redirect(url_for("login"))

TEMPLATE = """
<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>NexaTrack | Nexalog Solutions</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f1f5f9;color:#17283d;font-family:Arial,sans-serif}
header{background:#10263d;color:white;padding:22px 6%;display:flex;justify-content:space-between;align-items:center}
.brand{font-size:25px;font-weight:bold;letter-spacing:-1px}
.brand span{color:#38bdf8}
main{max-width:1050px;margin:40px auto;padding:0 20px}
.card{background:white;border:1px solid #dce5ed;border-radius:12px;padding:26px;margin-bottom:22px;box-shadow:0 3px 12px #16304c08}
.login{max-width:420px;margin:90px auto}
h1,h2{margin-top:0}
small,p{color:#64748b}
label{display:block;font-size:14px;font-weight:bold;margin:15px 0 7px}
input,select{width:100%;padding:12px;border:1px solid #cbd5e1;border-radius:6px;background:white}
button,.btn{background:#087eb4;color:white;border:0;border-radius:6px;padding:12px 19px;cursor:pointer;text-decoration:none;font-weight:bold;display:inline-block}
button{margin-top:15px}
table{width:100%;border-collapse:collapse}
th,td{text-align:left;padding:15px;border-bottom:1px solid #e2e8f0}
th{background:#f8fafc;font-size:13px;color:#475569}
td a{color:#087eb4;font-weight:bold;text-decoration:none}
.tag{background:#e0f2fe;color:#075985;padding:6px 10px;border-radius:20px;font-size:13px}
.error{color:#b91c1c;background:#fee2e2;padding:12px}
footer{text-align:center;color:#64748b;padding:25px;font-size:13px}
</style>
</head>
<body>
<header>
<div class="brand">Nexa<span>Track</span></div>
<div>Nexalog Solutions</div>
</header>
<main>
{% if view == 'login' %}
<div class="card login">
<h1>Connexion</h1>
<p>Plateforme interne de suivi logistique.</p>
{% if error %}<p class="error">{{ error }}</p>{% endif %}
<form method="post">
<input type="hidden" name="csrf" value="{{ csrf() }}">
<label>Identifiant</label>
<input name="username" required autocomplete="username">
<label>Mot de passe</label>
<input type="password" name="password" required autocomplete="current-password">
<button>Se connecter</button>
</form>
</div>
{% elif view == 'detail' %}
<div class="card">
<h1>Expédition {{ shipment.reference }}</h1>
<p>Destination : {{ shipment.destination }}</p>
<p>Statut : <span class="tag">{{ shipment.status }}</span></p>
<a class="btn" href="/">Retour au tableau de bord</a>
</div>
{% else %}
<h1>Tableau de bord logistique</h1>
<p>Utilisateur : {{ session.username }} | Rôle : {{ session.role }}</p>
<div class="card">
<h2>Suivi des expéditions</h2>
<table>
<thead><tr><th>Référence</th><th>Destination</th><th>Statut</th></tr></thead>
<tbody>
{% for s in shipments %}
<tr>
<td><a href="{{ url_for('detail', shipment_id=s.id) }}">{{ s.reference }}</a></td>
<td>{{ s.destination }}</td>
<td><span class="tag">{{ s.status }}</span></td>
</tr>
{% endfor %}
</tbody>
</table>
</div>
<div class="card">
<h2>Nouvelle expédition</h2>
<form method="post" action="/shipments">
<input type="hidden" name="csrf" value="{{ csrf() }}">
<label>Destination</label>
<input name="destination" maxlength="120" required>
<label>Statut</label>
<select name="status">
<option>En preparation</option>
<option>En transit</option>
<option>Livre</option>
</select>
<button>Enregistrer</button>
</form>
</div>
<form method="post" action="/logout">
<input type="hidden" name="csrf" value="{{ csrf() }}">
<button>Déconnexion</button>
</form>
{% endif %}
</main>
<footer>Nexalog Solutions — Application interne</footer>
</body>
</html>
"""

@app.route("/sensibilisation", methods=["GET", "POST"])
def sensibilisation():
    submitted = request.method == "POST"
    app.logger.warning("AWARENESS_%s user_id=%s", "REPORTED" if submitted else "PAGE_VIEW", session.get("uid"))
    return render_template_string("""<!DOCTYPE html><html lang="fr"><meta charset="UTF-8"><title>Sensibilisation Nexalog</title><body style="background:#f1f5f9;font-family:Arial;color:#10263d"><header style="background:#10263d;color:white;padding:25px;font-size:26px">NexaTrack | Nexalog Solutions</header><main style="background:white;max-width:650px;margin:60px auto;padding:30px;border-radius:12px"><h1>Exercice de sensibilisation au phishing</h1>{% if submitted %}<h2>Message signale avec succes</h2><p>Bravo ! Restez vigilant face aux messages suspects.</p>{% else %}<p>Vous participez a un exercice interne de sensibilisation.</p><h2>Les signaux d alerte</h2><ul><li>Expediteur inhabituel</li><li>Lien suspect</li><li>Demande urgente</li></ul><form method="post"><input type="hidden" name="csrf" value="{{ csrf() }}"><button style="background:#0879a4;color:white;padding:15px;border:0;border-radius:6px;cursor:pointer">Signaler le message suspect</button></form>{% endif %}<p>Aucune donnee personnelle ni mot de passe ne sera collecte.</p><a href="/">Retour au tableau de bord</a></main></body></html>""", submitted=submitted)

@app.route("/health")
def health():
    try:
        with db() as cur:
            cur.execute("SELECT 1")
        return {"service": "NexaTrack", "database": "OK"}
    except psycopg2.Error:
        app.logger.exception("Database health check failed")
        return {"service": "NexaTrack", "database": "KO"}, 503

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")[:80]
        password = request.form.get("password", "")[:256]
        with db() as cur:
            cur.execute(
                "SELECT * FROM app_users WHERE username=%s",
                (username,)
            )
            user = cur.fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session.update(uid=user["id"], username=user["username"],
                           role=user["role"])
            app.logger.info("LOGIN_OK user=%s ip=%s", username, request.remote_addr)
            return redirect(url_for("dashboard"))
        app.logger.warning("LOGIN_FAILED ip=%s", request.remote_addr)
        error = "Identifiants incorrects."
    return render_template_string(TEMPLATE, view="login", error=error)

@app.route("/")
def dashboard():
    with db() as cur:
        if session["role"] == "admin":
            cur.execute("SELECT * FROM shipments ORDER BY id")
        else:
            cur.execute(
                "SELECT * FROM shipments WHERE owner_id=%s ORDER BY id",
                (session["uid"],)
            )
        shipments = cur.fetchall()
    return render_template_string(TEMPLATE, view="dashboard", shipments=shipments)

@app.route("/shipments/<int:shipment_id>")
def detail(shipment_id):
    # Version d'audit : données fictives uniquement.
    # Contrôle de propriété à compléter lors de la remédiation.
    with db() as cur:
        cur.execute("SELECT * FROM shipments WHERE id=%s", (shipment_id,))
        shipment = cur.fetchone()
    if not shipment:
        abort(404)
    if session.get("role") != "admin" and shipment["owner_id"] != session.get("uid"):
        app.logger.warning("ACCESS_DENIED user_id=%s shipment=%s ip=%s", session.get("uid"), shipment_id, request.remote_addr)
        abort(404)
    return render_template_string(TEMPLATE, view="detail", shipment=shipment)

@app.post("/shipments")
def create_shipment():
    destination = request.form.get("destination", "").strip()
    status = request.form.get("status", "")
    if not destination or len(destination) > 120 or status not in (
        "En preparation", "En transit", "Livre"
    ):
        abort(400)
    with db() as cur:
        cur.execute(
            "INSERT INTO shipments(reference,destination,status,owner_id) VALUES (%s,%s,%s,%s)",
            ("NXL-" + secrets.token_hex(4).upper(), destination, status, session["uid"])
        )
    return redirect(url_for("dashboard"))

@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

def seed():
    with db() as cur:
        for name, role in (("admin", "admin"), ("demo1", "user"), ("demo2", "user")):
            password = getpass.getpass(f"Mot de passe {name} : ")
            if len(password) < 12:
                raise ValueError("12 caracteres minimum")
            cur.execute(
                "INSERT INTO app_users(username,password_hash,role) VALUES (%s,%s,%s) ON CONFLICT(username) DO NOTHING",
                (name, generate_password_hash(password), role)
            )
        for name, ref, destination in (
            ("demo1", "NXL-001", "Lyon"),
            ("demo2", "NXL-002", "Bordeaux")
        ):
            cur.execute(
                """INSERT INTO shipments(reference,destination,status,owner_id)
                SELECT %s,%s,'En transit',id FROM app_users WHERE username=%s
                ON CONFLICT(reference) DO NOTHING""",
                (ref, destination, name)
            )
    print("INITIALISATION NEXATRACK OK")

if __name__ == "__main__" and "seed" in sys.argv:
    seed()
