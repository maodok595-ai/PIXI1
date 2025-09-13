# Guide de Déploiement sur Render

## Configuration Render

### 🔧 Commandes de Build et Start

**Build Command :**
```
pip install -r requirements.txt
```

**Start Command :**
```
gunicorn --bind 0.0.0.0:$PORT app:app
```

### 🌍 Variables d'Environnement Requises

Dans les paramètres de votre service Render, configurez ces variables :

**Variables PayDunya (OBLIGATOIRES) :**
- `PAYDUNYA_MASTER_KEY` = Votre clé maître PayDunya
- `PAYDUNYA_PRIVATE_KEY` = Votre clé privée PayDunya 
- `PAYDUNYA_PUBLIC_KEY` = Votre clé publique PayDunya
- `PAYDUNYA_TOKEN` = Votre token PayDunya

**Variables Flask :**
- `SECRET_KEY` = Une clé secrète forte pour Flask (ex: généré avec `python -c "import secrets; print(secrets.token_hex())"`)
- `FLASK_DEBUG` = false (recommandé pour production)

**Note :** La variable `PORT` est automatiquement définie par Render, ne la configurez pas manuellement.

### 📁 Structure des Fichiers

```
votre-repo/
├── app.py                 # Application Flask principale
├── requirements.txt       # Dépendances Python (inclut gunicorn)
├── templates/
│   └── index.html        # Interface utilisateur
└── DEPLOY_RENDER.md      # Ce guide
```

### 🚀 Étapes de Déploiement

1. **Créer un service Web sur Render :**
   - Connectez votre repository GitHub/GitLab
   - Sélectionnez "Web Service"

2. **Configuration Build :**
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn --bind 0.0.0.0:$PORT app:app`

3. **Variables d'environnement :**
   - Ajoutez toutes les variables listées ci-dessus
   - **CRITIQUE :** Sans les clés PayDunya, les paiements ne fonctionneront pas

4. **Déployez :**
   - Render construira et démarrera votre app automatiquement
   - L'application sera disponible sur `https://votre-app.onrender.com`

### ✅ Vérification du Déploiement

- [ ] Application accessible sur l'URL Render
- [ ] Interface avec textarea visible
- [ ] Bouton "Payer 50F" fonctionnel
- [ ] Redirection PayDunya opérationnelle
- [ ] Génération et téléchargement PDF après paiement

### 🔍 Diagnostic

Si l'application ne démarre pas :

1. **Vérifiez les logs Render** pour les erreurs Python
2. **Confirmez la Start Command** : `gunicorn --bind 0.0.0.0:$PORT app:app`  
3. **Vérifiez requirements.txt** contient bien `gunicorn==21.2.0`
4. **Variables d'environnement** : Toutes les clés PayDunya sont-elles configurées ?

### 💡 Notes Importantes

- **Port Dynamique** : Render assigne automatiquement un port via $PORT, ne définissez pas PORT manuellement
- **Production** : Flask debug est désactivé automatiquement  
- **HTTPS** : Render fournit HTTPS automatiquement
- **PayDunya** : Utilisez vos vraies clés de production, pas sandbox