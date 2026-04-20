# SantéData Cameroun 🏥
### Application de collecte & analyse descriptive des données de santé
**TP INF232 – Développé en Python (Flask)**

## Technologies utilisées
- **Backend** : Python 3 + Flask + SQLAlchemy
- **Base de données** : SQLite (local) / PostgreSQL (production)
- **Frontend** : HTML5 + CSS3 + JavaScript + Chart.js
- **Déploiement** : Render.com

## Structure du projet
```
santedata/
├── app.py              # Application Flask principale
├── requirements.txt    # Dépendances Python
├── render.yaml         # Configuration déploiement
└── templates/
    └── index.html      # Interface utilisateur
```

## Fonctionnalités
- 📋 Collecte de données patients (accès libre)
- 📊 Analyse descriptive avec graphiques (accès admin)
- 🗃️ Tableau de bord complet (accès admin)
- 🔐 Protection par mot de passe des sections sensibles
- ⬇️ Export CSV des données

## Mot de passe admin
```
santedata2026
```

## Lancer en local
```bash
pip install -r requirements.txt
python app.py
```
