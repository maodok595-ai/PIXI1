from flask import Flask, render_template, request, redirect, url_for, session, send_file
import requests
import json
import os
from fpdf import FPDF
from datetime import datetime
import tempfile

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-here')

# Configuration PayDunya - Chargement depuis les variables d'environnement
PAYDUNYA_MASTER_KEY = os.environ.get('PAYDUNYA_MASTER_KEY')
PAYDUNYA_PRIVATE_KEY = os.environ.get('PAYDUNYA_PRIVATE_KEY')
PAYDUNYA_PUBLIC_KEY = os.environ.get('PAYDUNYA_PUBLIC_KEY')
PAYDUNYA_TOKEN = os.environ.get('PAYDUNYA_TOKEN')
PAYDUNYA_API_URL = "https://app.paydunya.com/api/v1/checkout-invoice/create"
PAYDUNYA_CHECK_URL = "https://app.paydunya.com/api/v1/checkout-invoice/confirm"

@app.route('/')
def index():
    """Page d'accueil avec le formulaire de saisie de texte"""
    return render_template('index.html')

@app.route('/payer', methods=['POST'])
def payer():
    """Route pour initier le paiement PayDunya"""
    # Récupérer le texte soumis par l'utilisateur
    texte_utilisateur = request.form.get('texte', '')
    
    if not texte_utilisateur.strip():
        return redirect(url_for('index', error='Veuillez saisir du texte'))
    
    # Stocker le texte en session pour l'utiliser après le paiement
    session['texte_utilisateur'] = texte_utilisateur
    
    # Vérifier que les clés API sont configurées
    if not all([PAYDUNYA_MASTER_KEY, PAYDUNYA_PRIVATE_KEY, PAYDUNYA_PUBLIC_KEY, PAYDUNYA_TOKEN]):
        return redirect(url_for('index', error='Configuration PayDunya incomplète'))
    
    # Préparer la requête PayDunya avec tous les headers requis
    headers = {
        'PAYDUNYA-MASTER-KEY': PAYDUNYA_MASTER_KEY,
        'PAYDUNYA-PRIVATE-KEY': PAYDUNYA_PRIVATE_KEY,
        'PAYDUNYA-PUBLIC-KEY': PAYDUNYA_PUBLIC_KEY,
        'PAYDUNYA-TOKEN': PAYDUNYA_TOKEN,
        'Content-Type': 'application/json'
    }
    
    # Créer la facture PayDunya
    invoice_data = {
        "invoice": {
            "total_amount": 50,  # 50 F CFA
            "description": "Génération de PDF à partir de texte",
        },
        "store": {
            "name": "Générateur PDF",
            "tagline": "Service de conversion texte vers PDF"
        },
        "actions": {
            "cancel_url": request.url_root,
            "return_url": f"{request.url_root}confirmation"
        }
    }
    
    try:
        # Envoyer la requête à PayDunya
        response = requests.post(PAYDUNYA_API_URL, 
                               headers=headers, 
                               data=json.dumps(invoice_data))
        
        if response.status_code == 200:
            result = response.json()
            
            # Vérifier le code de réponse PayDunya
            if result.get('response_code') == '00':
                # Stocker l'invoice token en session
                session['invoice_token'] = result.get('token')
                
                # Rediriger vers l'URL de paiement PayDunya
                checkout_url = result.get('response_text')  # PayDunya retourne l'URL dans response_text
                if checkout_url:
                    return redirect(checkout_url)
                else:
                    return "Erreur: URL de paiement non reçue de PayDunya"
            else:
                return f"Erreur PayDunya: {result.get('response_text', 'Erreur inconnue')}"
        else:
            return f"Erreur lors de la création de la facture PayDunya: {response.text}"
            
    except Exception as e:
        return f"Erreur de connexion à PayDunya: {str(e)}"

@app.route('/confirmation')
def confirmation():
    """Route de confirmation après paiement PayDunya"""
    # Récupérer les paramètres de retour de PayDunya
    token = request.args.get('token')
    
    if not token or token != session.get('invoice_token'):
        return "Erreur: Token de confirmation invalide"
    
    # Vérifier que les clés API sont configurées
    if not all([PAYDUNYA_MASTER_KEY, PAYDUNYA_PRIVATE_KEY, PAYDUNYA_PUBLIC_KEY, PAYDUNYA_TOKEN]):
        return "Erreur: Configuration PayDunya incomplète"
    
    # Vérifier le statut du paiement auprès de PayDunya
    headers = {
        'PAYDUNYA-MASTER-KEY': PAYDUNYA_MASTER_KEY,
        'PAYDUNYA-PRIVATE-KEY': PAYDUNYA_PRIVATE_KEY,
        'PAYDUNYA-PUBLIC-KEY': PAYDUNYA_PUBLIC_KEY,
        'PAYDUNYA-TOKEN': PAYDUNYA_TOKEN
    }
    
    try:
        # Vérification du statut de paiement
        check_url = f"{PAYDUNYA_CHECK_URL}/{token}"
        response = requests.get(check_url, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            
            if result.get('response_code') == '00':  # Paiement confirmé
                # Récupérer le texte de l'utilisateur
                texte_utilisateur = session.get('texte_utilisateur', '')
                
                if texte_utilisateur:
                    # Générer et envoyer le PDF
                    return generer_et_telecharger_pdf(texte_utilisateur)
                else:
                    return "Erreur: Texte non trouvé en session"
            else:
                return f"Paiement non confirmé: {result.get('response_text', 'Statut inconnu')}"
        else:
            return f"Erreur lors de la vérification du paiement: {response.text}"
            
    except Exception as e:
        return f"Erreur lors de la vérification: {str(e)}"

def generer_et_telecharger_pdf(texte):
    """Génère un PDF avec le texte et le propose en téléchargement"""
    try:
        # Créer un PDF avec FPDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font('Arial', 'B', 16)
        
        # Titre
        pdf.cell(0, 10, 'Document PDF Généré', 0, 1, 'C')
        pdf.ln(10)
        
        # Date de génération
        pdf.set_font('Arial', '', 10)
        date_generation = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        pdf.cell(0, 10, f'Généré le: {date_generation}', 0, 1, 'L')
        pdf.ln(10)
        
        # Contenu du texte
        pdf.set_font('Arial', '', 12)
        
        # Utiliser multi_cell pour le wrapping automatique du texte
        # Encoder le texte pour gérer les caractères spéciaux
        try:
            texte_encode = texte.encode('latin-1', 'replace').decode('latin-1')
        except:
            texte_encode = texte
        
        # Utiliser multi_cell pour gérer les longs textes et les retours à la ligne
        pdf.multi_cell(0, 8, texte_encode)
        
        # Créer un fichier temporaire pour le PDF
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
        pdf.output(temp_file.name)
        temp_file.close()
        
        # Envoyer le fichier en téléchargement
        try:
            response = send_file(
                temp_file.name,
                as_attachment=True,
                download_name=f'document_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf',
                mimetype='application/pdf'
            )
            # Nettoyer le fichier temporaire après envoi
            os.unlink(temp_file.name)
            return response
        except Exception as cleanup_error:
            # En cas d'erreur, essayer quand même de nettoyer
            try:
                os.unlink(temp_file.name)
            except:
                pass
            raise cleanup_error
        
    except Exception as e:
        return f"Erreur lors de la génération du PDF: {str(e)}"

if __name__ == '__main__':
    # Configuration sécurisée pour la production et Render
    debug_mode = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=debug_mode)