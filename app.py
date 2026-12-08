from flask import Flask, request, redirect, send_from_directory
from datetime import datetime
import os, json

app = Flask(__name__)

# ========== DONNEES ==========
alertes = [
    {"id": 1, "quartier": "Biyem-Assi", "type": "Électricité", "desc": "Coupure depuis 6h du matin", "heure": "08:15", "confirmations": 5, "statut": "En cours"},
    {"id": 2, "quartier": "Odza", "type": "Eau", "desc": "Pas d'eau depuis hier soir", "heure": "07:40", "confirmations": 3, "statut": "En cours"},
]

prochain_id = 3

QUARTIERS = ["Mokolo", "Biyem-Assi", "Odza", "Nkolbisson", "Mvog-Mbi", "Nlongkak", "Essos", "Melen", "Nkomo", "Etoudi"]

COORDS = {
    "Mokolo": [3.879, 11.504],
    "Biyem-Assi": [3.831, 11.486],
    "Odza": [3.808, 11.538],
    "Nkolbisson": [3.867, 11.453],
    "Mvog-Mbi": [3.859, 11.518],
    "Nlongkak": [3.868, 11.521],
    "Essos": [3.866, 11.535],
    "Melen": [3.846, 11.495],
    "Nkomo": [3.842, 11.540],
    "Etoudi": [3.889, 11.534]
}

# ========== STYLE ==========
STYLE = """
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="manifest" href="/static/manifest.json">
<meta name="theme-color" content="#0a7a42">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="apple-touch-icon" href="/static/icon.jpeg">
<link rel="icon" href="/static/icon.jpeg">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
*{font-family:'Poppins',sans-serif; box-sizing:border-box;}
body{background:#f0f2f5; margin:0; padding:0;}
.header{background:linear-gradient(135deg,#0a7a42,#00b894); color:white; padding:25px 15px 20px; text-align:center;}
.header h1{margin:0; font-size:26px;}
.header p{margin:5px 0 0; opacity:0.9; font-size:14px;}
.nav{background:white; display:flex; justify-content:space-around; padding:12px 5px; position:sticky; top:0; z-index:100; box-shadow:0 2px 8px rgba(0,0,0,0.1); font-size:13px;}
.nav a{color:#333; text-decoration:none; font-weight:600;}
.container{max-width:600px; margin:0 auto; padding:15px;}
.card{background:white; border-radius:14px; padding:15px; margin-bottom:12px; box-shadow:0 2px 8px rgba(0,0,0,0.07); border-left:6px solid #e53935;}
.card.eau{border-left-color:#1e88e5;}
.card.retabli{border-left-color:#43a047; opacity:0.75;}
.badge{display:inline-block; padding:4px 10px; border-radius:20px; font-size:12px; font-weight:700; color:white;}
.badge-elec{background:#e53935;}
.badge-eau{background:#1e88e5;}
.badge-statut{background:#ff9800;}
.badge-ok{background:#43a047;}
.btn{display:block; text-align:center; background:#0a7a42; color:white; padding:12px; border-radius:10px; text-decoration:none; font-weight:700; margin:10px 0; border:none; width:100%; font-size:16px; cursor:pointer;}
.btn-red{background:#e53935;}
.btn-green{background:#43a047;}
.btn-big{background:#ff6b00; font-size:18px; padding:15px;}
.btn-small{display:inline-block; width:auto; padding:8px 14px; font-size:14px; margin:5px 5px 0 0;}
input,select,textarea{width:100%; padding:13px; margin:8px 0; border:1px solid #ddd; border-radius:10px; font-size:15px; background:white;}
h2{font-size:20px;}
h3{font-size:17px;}
</style>
"""

def header(titre, sous=""):
    return f"""{STYLE}<div class="header"><h1>⚡ {titre}</h1><p>{sous}</p></div>
    <div class="nav"><a href="/">🏠 Accueil</a><a href="/signaler">➕ Signaler</a><a href="/carte">🗺️ Carte</a><a href="/statistiques">📊 Stats</a><a href="/apropos">👤 À propos</a></div><div class="container">"""

def footer():
    return "</div><p style='text-align:center;color:#888;font-size:12px;padding:20px;'>Yaoundé Alerte 2 - Fait pour les habitants de Yaoundé 🇨🇲</p>"

# ========== ACCUEIL ==========
@app.route("/")
def accueil():
    html = header("Yaoundé Alerte 2", "Eau & Électricité en temps réel à Yaoundé")
    html += '<a href="/signaler" class="btn btn-big">➕ SIGNALER UNE COUPURE</a>'
    html += f"<p><b>{len(alertes)} alertes</b> • Filtre :</p>"
    html += '<div><a href="/?filtre=Tous" class="btn btn-small">Tous</a> <a href="/?filtre=Électricité" class="btn btn-small btn-red">💡 Électricité</a> <a href="/?filtre=Eau" class="btn btn-small" style="background:#1e88e5;">💧 Eau</a></div><br>'
    
    filtre = request.args.get("filtre", "Tous")
    liste = alertes if filtre == "Tous" else [a for a in alertes if a["type"] == filtre]
    
    if not liste:
        html += "<div class='card'><p>Aucune alerte pour le moment. Tout va bien ! ✅</p></div>"
    
    for a in reversed(liste):
        classe = "eau" if a["type"] == "Eau" else ""
        if a["statut"] == "Rétabli":
            classe += " retabli"
        badge = "badge-eau" if a["type"] == "Eau" else "badge-elec"
        icone = "💧" if a["type"] == "Eau" else "💡"
        html += f"""
        <div class="card {classe}">
            <span class="badge {badge}">{icone} {a["type"]}</span>
            <span class="badge badge-statut">📍 {a["quartier"]}</span>
            <span class="badge {'badge-ok' if a['statut']=='Rétabli' else 'badge-statut'}">{a["statut"]}</span>
            <h3>{a["desc"]}</h3>
            <p style="color:#666;font-size:13px;">🕐 {a["heure"]} • ✅ {a["confirmations"]} confirmations</p>
            <a href="/confirmer/{a["id"]}" class="btn btn-small">✅ Moi aussi</a>
            <a href="/retabli/{a["id"]}" class="btn btn-small btn-green">✅ Rétabli ?</a>
        </div>
        """
    return html + footer()

# ========== SIGNALER ==========
@app.route("/signaler", methods=["GET", "POST"])
def signaler():
    global prochain_id
    if request.method == "POST":
        quartier = request.form.get("quartier")
        typ = request.form.get("type")
        desc = request.form.get("desc")
        heure = datetime.now().strftime("%H:%M")
        alertes.append({"id": prochain_id, "quartier": quartier, "type": typ, "desc": desc, "heure": heure, "confirmations": 1, "statut": "En cours"})
        prochain_id += 1
        return redirect("/")
    options = "".join([f"<option>{q}</option>" for q in QUARTIERS])
    return header("Signaler une coupure", "Aide ton quartier en 10 secondes") + f"""
    <form method="POST">
        <label>📍 Ton quartier</label>
        <select name="quartier">{options}</select>
        <label>💡 Type de coupure</label>
        <select name="type"><option>Électricité</option><option>Eau</option></select>
        <label>📝 Décris ce qui se passe</label>
        <textarea name="desc" placeholder="Ex : Coupure depuis 6h du matin..." required></textarea>
        <button class="btn btn-big" type="submit">🚀 ENVOYER L'ALERTE</button>
    </form>
    """ + footer()

# ========== CONFIRMER / RETABLI ==========
@app.route("/confirmer/<int:id_alerte>")
def confirmer(id_alerte):
    for a in alertes:
        if a["id"] == id_alerte:
            a["confirmations"] += 1
    return redirect("/")

@app.route("/retabli/<int:id_alerte>")
def retabli(id_alerte):
    for a in alertes:
        if a["id"] == id_alerte:
            a["statut"] = "Rétabli"
    return redirect("/")

# ========== CARTE ==========
@app.route("/carte")
def carte():
    points = ""
    for a in alertes:
        if a["quartier"] in COORDS:
            lat, lon = COORDS[a["quartier"]]
            couleur = "blue" if a["type"] == "Eau" else "red"
            if a["statut"] == "Rétabli":
                couleur = "green"
            points += f"L.marker([{lat}, {lon}]).addTo(map).bindPopup('<b>{a['quartier']}</b><br>{a['type']} - {a['desc']}<br>{a['statut']}');\n"
    return header("Carte des coupures", "Où ça coupe à Yaoundé ?") + f"""
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <div id="map" style="height:450px; border-radius:14px;"></div>
    <script>
    var map = L.map('map').setView([3.848, 11.502], 13);
    L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png').addTo(map);
    {points}
    </script>
    <p style="font-size:13px;color:#666;">🔴 Électricité • 🔵 Eau • 🟢 Rétabli</p>
    """ + footer()

# ========== STATISTIQUES ==========
@app.route("/statistiques")
def stats():
    total = len(alertes)
    elec = len([a for a in alertes if a["type"] == "Électricité"])
    eau = len([a for a in alertes if a["type"] == "Eau"])
    retablis = len([a for a in alertes if a["statut"] == "Rétabli"])
    return header("Statistiques", "Les chiffres de Yaoundé") + f"""
    <div class="card" style="text-align:center;"><h2>{total}</h2><p>Total alertes</p></div>
    <div class="card" style="text-align:center;"><h2>💡 {elec} / 💧 {eau}</h2><p>Électricité / Eau</p></div>
    <div class="card" style="text-align:center;"><h2>✅ {retablis} rétablies</h2><p>Problèmes résolus</p></div>
    <div class="card"><h3>Par quartier :</h3>
    {''.join([f"<p>📍 {q} : {len([a for a in alertes if a['quartier']==q])} alerte(s)</p>" for q in QUARTIERS if len([a for a in alertes if a['quartier']==q])>0]) or "<p>Aucune donnée</p>"}
    </div>
    """ + footer()

# ========== A PROPOS ==========
@app.route("/apropos")
def apropos():
    return header("À propos", "Qui a créé l'application ?") + """
    <div class="card" style="text-align:center; padding:30px 20px;">
        <img src="/static/icon.jpeg" style="width:120px; height:120px; border-radius:50%; object-fit:cover; border:4px solid #0a7a42;">
        <h2 style="margin-top:15px;">SAMENI CALICE</h2>
        <p><b>Créateur de Yaoundé Alerte 2 • Yaoundé 🇨🇲</b></p>
        <p style="text-align:left; line-height:1.7;">
        Bonjour ! Je suis un habitant de Yaoundé.<br><br>
        J'ai créé cette application parce que je suis fatigué des coupures d'eau et d'électricité sans savoir ce qui se passe.<br><br>
        Ici, tout le monde peut signaler une coupure dans son quartier, confirmer si c'est vrai, et voir sur la carte où ça coupe.<br><br>
        Mon objectif : que les habitants de Yaoundé s'entraident et soient informés en temps réel.
        </p>
        <p style="margin-top:20px;">
            <span class="badge badge-elec">💡 Électricité</span>
            <span class="badge badge-eau">💧 Eau</span>
        </p>
        <p style="color:#666; font-size:13px; margin-top:15px;">Version 2.0 • Fait avec ❤️ pour Yaoundé</p>
    </div>
    <a href="/" class="btn">⬅️ Retour à l'accueil</a>
    """ + footer()

# ========== FICHIERS STATIQUES ==========
@app.route("/static/<path:filename>")
def static_files(filename):
    return send_from_directory("static", filename)

@app.route("/static/manifest.json")
def manifest():
    return {
        "name": "Yaoundé Alerte 2",
        "short_name": "Alerte 2",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#0a7a42",
        "theme_color": "#0a7a42",
        "icons": [{"src": "/static/icon.jpeg", "sizes": "512x512", "type": "image/jpeg"}]
    }

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)