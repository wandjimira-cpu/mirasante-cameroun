from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from functools import wraps
import os
import json

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'santedata_secret_2026')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///santedata.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ─────────────── MODELE BASE DE DONNÉES ───────────────
class Patient(db.Model):
    id           = db.Column(db.Integer, primary_key=True)
    nom          = db.Column(db.String(100), nullable=False)
    sexe         = db.Column(db.String(20), nullable=False)
    age          = db.Column(db.Integer, nullable=False)
    region       = db.Column(db.String(50), nullable=False)
    quartier     = db.Column(db.String(100), default='–')
    structure    = db.Column(db.String(100), default='–')
    pathologie   = db.Column(db.String(100), nullable=False)
    statut       = db.Column(db.String(50), nullable=False)
    poids        = db.Column(db.String(20), default='–')
    tension      = db.Column(db.String(20), default='–')
    temperature  = db.Column(db.String(20), default='–')
    instruction  = db.Column(db.String(50), default='–')
    notes        = db.Column(db.Text, default='')
    date_visite  = db.Column(db.String(20), default='')
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id':          self.id,
            'nom':         self.nom,
            'sexe':        self.sexe,
            'age':         self.age,
            'region':      self.region,
            'quartier':    self.quartier,
            'structure':   self.structure,
            'pathologie':  self.pathologie,
            'statut':      self.statut,
            'poids':       self.poids,
            'tension':     self.tension,
            'temperature': self.temperature,
            'instruction': self.instruction,
            'notes':       self.notes,
            'date_visite': self.date_visite,
            'created_at':  self.created_at.strftime('%Y-%m-%d %H:%M')
        }

with app.app_context():
    db.create_all()

# ─────────────── MOT DE PASSE ADMIN ───────────────
MOT_DE_PASSE = os.environ.get('ADMIN_PASSWORD', 'santedata2026')

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin'):
            return jsonify({'error': 'Non autorisé'}), 401
        return f(*args, **kwargs)
    return decorated

# ─────────────── ROUTES ───────────────

@app.route('/')
def index():
    return render_template('index.html')

# Connexion admin
@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    if data and data.get('password') == MOT_DE_PASSE:
        session['admin'] = True
        return jsonify({'success': True})
    return jsonify({'success': False, 'message': 'Mot de passe incorrect'}), 401

# Déconnexion admin
@app.route('/api/logout', methods=['POST'])
def logout():
    session.pop('admin', None)
    return jsonify({'success': True})

# Vérifier si admin connecté
@app.route('/api/check-auth')
def check_auth():
    return jsonify({'admin': session.get('admin', False)})

# Enregistrer un patient (accès libre)
@app.route('/api/patients', methods=['POST'])
def add_patient():
    data = request.get_json()
    required = ['nom', 'sexe', 'age', 'region', 'pathologie', 'statut']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'Champ manquant: {field}'}), 400
    try:
        patient = Patient(
            nom         = data['nom'],
            sexe        = data['sexe'],
            age         = int(data['age']),
            region      = data['region'],
            quartier    = data.get('quartier', '–') or '–',
            structure   = data.get('structure', '–') or '–',
            pathologie  = data['pathologie'],
            statut      = data['statut'],
            poids       = data.get('poids', '–') or '–',
            tension     = data.get('tension', '–') or '–',
            temperature = data.get('temperature', '–') or '–',
            instruction = data.get('instruction', '–') or '–',
            notes       = data.get('notes', ''),
            date_visite = data.get('date_visite', datetime.utcnow().strftime('%Y-%m-%d'))
        )
        db.session.add(patient)
        db.session.commit()
        return jsonify({'success': True, 'id': patient.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Liste tous les patients (admin uniquement)
@app.route('/api/patients', methods=['GET'])
@admin_required
def get_patients():
    patients = Patient.query.order_by(Patient.created_at.desc()).all()
    return jsonify([p.to_dict() for p in patients])

# Statistiques pour l'analyse (admin uniquement)
@app.route('/api/stats', methods=['GET'])
@admin_required
def get_stats():
    patients = Patient.query.all()
    n = len(patients)
    if n == 0:
        return jsonify({'total': 0})

    # Âge moyen
    ages = [p.age for p in patients if p.age]
    age_moyen = round(sum(ages) / len(ages)) if ages else 0

    # Compter par pathologie
    patho_count = {}
    for p in patients:
        patho_count[p.pathologie] = patho_count.get(p.pathologie, 0) + 1

    # Compter par sexe
    sexe_count = {}
    for p in patients:
        sexe_count[p.sexe] = sexe_count.get(p.sexe, 0) + 1

    # Compter par région
    region_count = {}
    for p in patients:
        region_count[p.region] = region_count.get(p.region, 0) + 1

    # Compter par statut
    statut_count = {}
    for p in patients:
        statut_count[p.statut] = statut_count.get(p.statut, 0) + 1

    # Tranches d'âge
    tranches = {'0–14': 0, '15–29': 0, '30–44': 0, '45–59': 0, '60+': 0}
    for p in patients:
        a = p.age
        if a < 15:      tranches['0–14'] += 1
        elif a < 30:    tranches['15–29'] += 1
        elif a < 45:    tranches['30–44'] += 1
        elif a < 60:    tranches['45–59'] += 1
        else:           tranches['60+'] += 1

    # Évolution par date
    date_count = {}
    for p in patients:
        d = p.date_visite or p.created_at.strftime('%Y-%m-%d')
        date_count[d] = date_count.get(d, 0) + 1

    # Pathologie dominante
    top_patho = max(patho_count, key=patho_count.get) if patho_count else '–'
    taux_critique = round(statut_count.get('Critique', 0) / n * 100)

    return jsonify({
        'total':         n,
        'age_moyen':     age_moyen,
        'top_patho':     top_patho,
        'top_patho_n':   patho_count.get(top_patho, 0),
        'taux_critique': f"{taux_critique}%",
        'patho_count':   patho_count,
        'sexe_count':    sexe_count,
        'region_count':  region_count,
        'statut_count':  statut_count,
        'tranches_age':  tranches,
        'date_count':    dict(sorted(date_count.items()))
    })

# Export CSV (admin uniquement)
@app.route('/api/export-csv')
@admin_required
def export_csv():
    from flask import Response
    patients = Patient.query.order_by(Patient.created_at.desc()).all()
    lines = ['#,Nom,Age,Sexe,Region,Quartier,Structure,Pathologie,Statut,Poids,Tension,Temperature,Instruction,Date']
    for i, p in enumerate(patients, 1):
        lines.append(f'{i},"{p.nom}",{p.age},{p.sexe},{p.region},"{p.quartier}","{p.structure}",{p.pathologie},{p.statut},{p.poids},{p.tension},{p.temperature},{p.instruction},{p.date_visite}')
    csv_content = '\n'.join(lines)
    return Response(
        '\ufeff' + csv_content,
        mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename=santedata_{datetime.utcnow().strftime("%Y-%m-%d")}.csv'}
    )

if __name__ == '__main__':
    app.run(debug=True)
