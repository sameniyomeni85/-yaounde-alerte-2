import os
from flask import Flask, request, redirect, url_for, session
from datetime import datetime
from collections import Counter
app = Flask(__name__)
app.secret_key = "yaounde-alerte-secret-123"

alertes = [
    {"id": 1, "quartier": "Biyem-Assi", "type": "Électricité", "desc": "Coupure depuis 6h du matin", "heure": "08:15", "confirmations": 5, "statut": "En cours"},
    {"id": 2, "quartier": "Odza", "type": "Eau", "desc": "Pas d'eau depuis hier soir", "heure": "07:40", "confirmations": 3, "statut": "En cours"},
]
prochain_id = 3
QUARTIERS = ["Mokolo", "Biyem-Assi", "Odza", "Mvog-Mbi", "Nlongkak", "Essos", "Ngoa-Ekelle", "Melen", "Emana", "Nkolbisson"]
COORDS = {
    "Mokolo": [3.879, 11.504],
    "Biyem-Assi": [3.831, 11.486],
    "Odza": [3.813, 11.521],
    "Mvog-Mbi": [3.849, 11.516],
    "Nlongkak": [3.876, 11.521],
    "Essos": [3.869, 11.529],
    "Ngoa-Ekelle": [3.859, 11.501],
    "Melen": [3.855, 11.492],
    "Emana": [3.895, 11.512],
    "Nkolbisson": [3.857, 11.461],
}

STYLE = """
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700;800&display=swap" rel="stylesheet">
<link rel="manifest" href="/static/manifest.json">
<meta name="theme-color" content="#0a7a42">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Yaoundé Alerte">
<link rel="apple-touch-icon" href="/static/photo.jpg">
<link rel="icon" href="/static/photo.jpg">
<style>
*{font-family:'Poppins',Arial,sans-serif}
body{background:#f0f2f5;margin:0;padding:0;color:#1a1a1a}
.header{background:linear-gradient(135deg,#0a7a42,#00b894);color:white;padding:26px 15px;text-align:center}
.header h1{margin:0;font-size:30px;font-weight:800}
.header p{margin:8px 0 0;font-size:15px;opacity:0.95}
.nav{background:white;padding:12px;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,0.1);position:sticky;top:0;z-index:1000}
.nav a{text-decoration:none;color:#0a7a42;font-weight:700;margin:0 6px;padding:9px 13px;border-radius:20px;font-size:14px}
.nav a:hover{background:#e6f4ec}
.container{max-width:800px;margin:20px auto;padding:0 15px}
.card{background:white;border-radius:16px;padding:18px;margin-bottom:15px;box-shadow:0 3px 12px rgba(0,0,0,0.08);border-left:6px solid #e53935}
.card.eau{border-left-color:#1e88e5}
.card.retabli{border-left-color:#43a047;opacity:0.85}
.card h3{font-size:18px;font-weight:700;line-height:1.4}
.card p{font-size:15px;line-height:1.6}
.badge{display:inline-block;padding:5px 12px;border-radius:20px;color:white;font-size:13px;font-weight:700}
.badge-elec{background:#e53935}
.badge-eau{background:#1e88e5}
.btn{border:none;padding:11px 16px;border-radius:10px;font-weight:700;cursor:pointer;font-size:15px}
.btn-red{background:#e53935;color:white}
.btn-green{background:#43a047;color:white}
.btn-big{background:#ff6d00;color:white;padding:15px 22px;font-size:17px;width:100%;border-radius:12px}
.btn-disabled{background:#ccc;color:#666;cursor:not-allowed}
input,select{padding:12px;width:100%;border:1.5px solid #ddd;border-radius:10px;font-size:16px;box-sizing:border-box}
label{font-weight:700;font-size:15px}
.stat-box{background:white;border-radius:14px;padding:16px;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,0.08)}
.stat-box h2{font-size:28px;font-weight:800}
.legende{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.legende span{background:#f8f9fa;padding:7px 12px;border-radius:20px;font-size:13px;font-weight:600;border:1px solid #eee}
</style>
"""

def header(titre, sous=""):
    return f"""{STYLE}<div class="header"><h1>⚡ {titre}</h1><p>{sous}</p></div>
    <div class="nav"><a href="/">🏠 Accueil</a><a href="/signaler">➕ Signaler</a><a href="/carte">🗺️ Carte</a><a href="/statistiques">📊 Statistiques</a><a href="/apropos">👤 À propos</a></div><div class="container">"""

def footer():
    return "</div><p style='text-align:center;color:#888;font-size:13px;padding:20px;font-weight:600'>Yaoundé Alerte 2 - Fait pour les habitants de Yaoundé 🇨🇲</p>"

@app.route("/")
def accueil():
    filtre = request.args.get("filtre", "Tous")
    liste = alertes
    if filtre != "Tous":
        liste = [a for a in alertes if a["type"] == filtre]
    html = header("Yaoundé Alerte 2", "Coupures d'eau et d'électricité à Yaoundé - en temps réel")
    html += f"<div style='display:flex;gap:10px;margin-bottom:15px'><a href='/?filtre=Tous' style='flex:1;text-align:center;background:white;padding:11px;border-radius:12px;text-decoration:none;color:#222;font-weight:700'>Tous</a><a href='/?filtre=Électricité' style='flex:1;text-align:center;background:white;padding:11px;border-radius:12px;text-decoration:none;color:#222;font-weight:700'>💡 Électricité</a><a href='/?filtre=Eau' style='flex:1;text-align:center;background:white;padding:11px;border-radius:12px;text-decoration:none;color:#222;font-weight:700'>💧 Eau</a></div>"
    if not liste:
        html += "<div class='card retabli'><h3>✅ Aucune alerte pour le moment. Tout va bien !</h3></div>"
    voted = session.get("voted", [])
    for a in reversed(liste):
        emoji = "💡" if a["type"] == "Électricité" else "💧"
        badge = "badge-elec" if a["type"] == "Électricité" else "badge-eau"
        classe = "card eau" if a["type"] == "Eau" else "card"
        if a.get("statut") == "Rétabli":
            classe += " retabli"
        html += f"<div class='{classe}'>"
        html += f"<span class='badge {badge}'>{emoji} {a['type']}</span> <span style='float:right;font-weight:700'>📍 {a['quartier']}</span>"
        html += f"<h3>{a['desc']}</h3>"
        html += f"<p style='color:#666'>👥 <b>{a['confirmations']} personnes confirment</b> • Signalé à {a['heure']} • Statut : <b>{a.get('statut', 'En cours')}</b></p>"
        if a.get("statut") == "Rétabli":
            deja_vote = False
        else:
            deja_vote = a["id"] in voted
        if deja_vote:
            html += f"<button class='btn btn-disabled' disabled>✅ Tu as déjà confirmé</button> "
        else:
            html += f"<form action='/confirmer/{a['id']}' method='POST' style='display:inline;'><button class='btn btn-red' type='submit'>Moi aussi, j'ai la coupure !</button></form> "
        html += f"<form action='/resolu/{a['id']}' method='POST' style='display:inline;'><button class='btn btn-green' type='submit'>✅ C'est rétabli !</button></form>"
        html += "</div>"
    html += footer()
    return html

@app.route("/confirmer/<int:alerte_id>", methods=["POST"])
def confirmer(alerte_id):
    voted = session.get("voted", [])
    if alerte_id in voted:
        return redirect(url_for("accueil"))
    for a in alertes:
        if a["id"] == alerte_id:
            if a.get("statut") == "Rétabli":
                a["statut"] = "En cours"
                a["confirmations"] = 1
            else:
                a["confirmations"] += 1
            voted.append(alerte_id)
            session["voted"] = voted
            break
    return redirect(url_for("accueil"))

@app.route("/resolu/<int:alerte_id>", methods=["POST"])
def resolu(alerte_id):
    for a in alertes:
        if a["id"] == alerte_id:
            a["statut"] = "Rétabli"
            a["confirmations"] = 0
            break
    voted = session.get("voted", [])
    if alerte_id in voted:
        voted.remove(alerte_id)
        session["voted"] = voted
    return redirect(url_for("accueil"))

@app.route("/signaler", methods=["GET", "POST"])
def signaler():
    global prochain_id
    if request.method == "POST":
        quartier = request.form.get("quartier")
        type_coupure = request.form.get("type")
        desc = request.form.get("desc")
        heure = datetime.now().strftime("%H:%M")
        alertes.append({"id": prochain_id, "quartier": quartier, "type": type_coupure, "desc": desc, "heure": heure, "confirmations": 1, "statut": "En cours"})
        prochain_id += 1
        return redirect(url_for("accueil"))
    options = "".join([f'<option>{q}</option>' for q in QUARTIERS])
    return f"""{header("Signaler une coupure", "Aide ton quartier en 10 secondes")}
    <div class="card" style="border-left-color:#ff6d00">
    <form method="POST">
        <label>📍 Quartier :</label><br><br>
        <select name="quartier">{options}</select><br><br>
        <label>⚡ Type :</label><br><br>
        <select name="type"><option>Électricité</option><option>Eau</option></select><br><br>
        <label>📝 Description :</label><br><br>
        <input type="text" name="desc" placeholder="Ex : Coupure depuis 2h" required><br><br>
        <button class="btn btn-big" type="submit">🚨 Envoyer l'alerte</button>
    </form></div>{footer()}"""

@app.route("/statistiques")
def statistiques():
    total_alertes = len(alertes)
    total_confirmations = sum(a["confirmations"] for a in alertes)
    par_quartier = Counter(a["quartier"] for a in alertes)
    top_quartiers = par_quartier.most_common(5)
    par_type = Counter(a["type"] for a in alertes)
    nb_eau = par_type.get("Eau", 0)
    nb_elec = par_type.get("Électricité", 0)
    quartier_top = top_quartiers[0][0] if top_quartiers else "Aucun"
    nb_top = top_quartiers[0][1] if top_quartiers else 0
    html = header("Statistiques", "Les quartiers les plus touchés à Yaoundé")
    html += f"<div style='display:flex;gap:10px'><div class='stat-box' style='flex:1'><h2 style='margin:0;color:#e53935'>{total_alertes}</h2><p>Alertes signalées</p></div><div class='stat-box' style='flex:1'><h2 style='margin:0;color:#1e88e5'>{total_confirmations}</h2><p>Confirmations</p></div></div><br>"
    html += f"<div class='card' style='border-left-color:#ff6d00'><h3>🏆 Quartier le plus coupé : {quartier_top}</h3><p>Avec <b>{nb_top}</b> alertes</p><p>💡 Électricité : <b>{nb_elec}</b> alertes | 💧 Eau : <b>{nb_eau}</b> alertes</p></div>"
    html += "<div class='card'><h3>📊 Top 5 des quartiers les plus coupés</h3>"
    if not top_quartiers:
        html += "<p>Pas encore de données</p>"
    else:
        for i, (quartier, nb) in enumerate(top_quartiers, 1):
            barre = "█" * nb
            html += f"<p>{i}. <b>{quartier}</b> - {nb} coupure(s) <span style='color:#e53935'>{barre}</span></p>"
    html += "</div>"
    html += "<div class='card'><h3>📋 Toutes les alertes</h3>"
    for a in alertes:
        html += f"<p>{a['quartier']} - {a['type']} - {a['confirmations']} confirmations - {a.get('statut', 'En cours')}</p>"
    html += "</div>" + footer()
    return html

@app.route("/carte")
def carte():
    points = []
    for quartier in QUARTIERS:
        lat, lon = COORDS[quartier]
        a_eau = len([a for a in alertes if a["quartier"] == quartier and a["type"] == "Eau" and a.get("statut", "En cours") == "En cours"])
        a_elec = len([a for a in alertes if a["quartier"] == quartier and a["type"] == "Électricité" and a.get("statut", "En cours") == "En cours"])
        if a_eau > 0 and a_elec > 0:
            couleur = "purple"
            texte = f"{quartier} - Eau + Electricite coupees ! ({a_eau + a_elec} coupures)"
            rayon = 18
        elif a_elec > 0:
            couleur = "red"
            texte = f"{quartier} - Electricite coupee ({a_elec})"
            rayon = 16
        elif a_eau > 0:
            couleur = "blue"
            texte = f"{quartier} - Eau coupee ({a_eau})"
            rayon = 16
        else:
            couleur = "green"
            texte = f"{quartier} - OK, pas de coupure"
            rayon = 12
        points.append({"lat": lat, "lon": lon, "couleur": couleur, "texte": texte, "rayon": rayon})
    js_points = ""
    for p in points:
        js_points += f"""L.circleMarker([{p['lat']}, {p['lon']}], {{color: '{p['couleur']}', fillColor: '{p['couleur']}', fillOpacity: 0.85, radius: {p['rayon']}}}).addTo(map).bindPopup("{p['texte']}");"""
    return f"""{header("Carte de Yaoundé", "Vois en un coup d'oeil ou ca coupe")}
    <div class="card" style="border-left-color:#1e88e5">
    <h3 style="margin-top:0">Légende :</h3>
    <div class="legende">
      <span>🔴 Électricité</span>
      <span>🔵 Eau</span>
      <span>🟣 Eau + Électricité</span>
      <span>🟢 Normal</span>
    </div>
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <div id="map" style="height: 550px; width: 100%; border-radius:12px;"></div>
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <script>
        var map = L.map('map').setView([3.848, 11.502], 13);
        L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{maxZoom: 19, attribution: '© OpenStreetMap'}}).addTo(map);
        {js_points}
    </script></div>{footer()}"""

@app.route("/apropos")
def apropos():
    html = header("À propos du créateur", "Celui qui a créé Yaoundé Alerte 2")
    html += """
    <div class="card" style="border-left-color:#0a7a42;text-align:center">
    <img src="/static/photo.jpg" onerror="this.style.display='none';document.getElementById('emoji-fallback').style.display='block'" style="width:150px;height:150px;object-fit:cover;border-radius:50%;border:4px solid #0a7a42">
    <div id="emoji-fallback" style="font-size:80px;display:none">👤</div>
    <h2 style="margin:10px 0 5px">SAMENI CALICE</h2>
    <p style="color:#0a7a42;font-weight:700;margin:0">Créatrice de Yaoundé Alerte 2 • Yaoundé 🇨🇲</p>
    <p style="font-size:15px;line-height:1.7;margin-top:15px;text-align:left">
    Bonjour ! Je suis une habitante de Yaoundé.<br><br>
    J'ai créé ce site parce que j'en avais marre de ne jamais savoir quand l'eau ou l'électricité allait revenir dans mon quartier.<br><br>
    L'idée est simple : si on signale tous ensemble, on sait tous en temps réel où ça coupe à Yaoundé.
    </p>
    <p style="font-size:15px;line-height:1.7;text-align:left">
    <b>🎯 Mission :</b> Aider les habitants de Yaoundé à s'entraider.<br>
    <b>📍 Ville :</b> Yaoundé, Cameroun<br>
    <b>📅 Créé en :</b> Décembre 2026
    </p>
    <a href="/" style="display:inline-block;background:#0a7a42;color:white;padding:12px 20px;border-radius:10px;text-decoration:none;font-weight:700;margin-top:10px">Voir les alertes →</a>
    </div>
    <div class="card" style="border-left-color:#0a7a42;text-align:center">
    <h3>📱 Installer l'appli sur ton téléphone</h3>
    <p>Sur Android Chrome : ⋮ > <b>Ajouter à l'écran d'accueil</b><br>Sur iPhone Safari : Partager > <b>Sur l'écran d'accueil</b></p>
    </div>
    """ + footer()
    return html

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)