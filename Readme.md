# CampusConnect — Notification Service

Microservice de gestion et d'envoi de notifications de l'écosystème **CampusConnect**, conçu avec **FastAPI**, **Pydantic** et **Pydantic Settings**. Il expose une API REST documentée (OpenAPI / Swagger UI), gère la configuration locale ou centralisée (`.env` / Config Server / Eureka) et assure l'envoi de notifications par **e-mail via SMTP** (compatible avec **Brevo**), tout en conservant une architecture modulaire et testable.

---

## Table des matières

- [Présentation du service](#présentation-du-service)
- [Architecture logicielle](#architecture-logicielle)
- [Fonctionnalités clés](#fonctionnalités-clés)
- [Arborescence du projet](#arborescence-du-projet)
- [Configuration de l'environnement (`.env`)](#configuration-de-lenvironnement-env)
- [Installation et exécution locale](#installation-et-exécution-locale)
- [Endpoints et exemples d'utilisation](#endpoints-et-exemples-dutilisation)
- [Tests unitaires et d'intégration](#tests-unitaires-et-dintégration)
- [Conteneurisation avec Docker](#conteneurisation-avec-docker)
- [Sécurité et bonnes pratiques](#sécurité-et-bonnes-pratiques)

---

## Présentation du service

`campusconnect-notification-service` centralise l'émission des notifications applicatives de **CampusConnect** (port `8006` par défaut). Il traite les requêtes d'envoi via une couche applicative dédiée, délègue la livraison au canal configuré (`EMAIL`), journalise le résultat (`SENT`, `FAILED`, `NOT_CONFIGURED`) et retourne une réponse structurée au client appelant.

---

## Architecture logicielle

Le projet est organisé selon une approche en couches inspirée de l'architecture hexagonale afin de séparer les règles métier des détails techniques :

- **Domaine (`app/domain/`)** : définit les modèles de données et énumérations (`NotificationChannel`, `NotificationStatus`, structures de requête et de réponse).
- **Application (`app/application/`)** : orchestre les cas d'utilisation (`NotificationUseCase`), prépare les contenus (texte brut et HTML) et coordonne l'appel aux canaux d'envoi.
- **Infrastructure (`app/infrastructure/`)** :
  - **API (`app/infrastructure/api/`)** : expose les routes HTTP FastAPI (`/health`, `/api/notifications/send`, etc.).
  - **Canaux (`app/infrastructure/channels/`)** : implémente les adaptateurs d'envoi (`BaseNotificationSender`, `EmailNotificationSender` via `smtplib` et `STARTTLS`).
- **Configuration (`app/core/config.py`)** : centralise les paramètres typés via `pydantic-settings`, prend en charge le chargement optionnel depuis un Config Server et prépare l'intégration Eureka.

---

## Fonctionnalités clés

- **Envoi d'e-mails SMTP** : prise en charge de `smtp-relay.brevo.com` (ou de tout serveur SMTP standard) avec authentification, `STARTTLS`, expéditeur validé (`SMTP_FROM_EMAIL`) et nom d'expéditeur (`SMTP_SENDER_NAME`).
- **Gestion maîtrisée des erreurs** : les erreurs réseau ou SMTP (ex. coupure de connexion ou rejet côté fournisseur) sont capturées proprement et remontées avec le statut `FAILED` sans provoquer d'erreur serveur non gérée (`500`).
- **Documentation interactive** : accès direct à Swagger UI sur `/docs` et au schéma OpenAPI sur `/openapi.json`.
- **Qualité et fiabilité** : suite de tests automatisés (`pytest`) couvrant les cas unitaires et les routes API.
- **Préparation au déploiement** : fichiers `Dockerfile` et `docker-compose.yml` fournis pour l'exécution conteneurisée.

---

## Arborescence du projet

```text
campusconnect-notification-service/
├── app/
│   ├── application/
│   │   └── notification_use_case.py
│   ├── core/
│   │   └── config.py
│   ├── domain/
│   │   └── notification.py
│   └── infrastructure/
│       ├── api/
│       │   └── routes.py
│       └── channels/
│           ├── base_sender.py
│           └── email_sender.py
├── tests/
│   ├── integration/
│   │   └── test_api_routes.py
│   └── unit/
│       └── test_notification_service.py
├── Dockerfile
├── docker-compose.yml
├── pytest.ini
├── requirements.txt
└── README.md
```

---

## Configuration de l'environnement (`.env`)

Créez un fichier `.env` à la racine du projet (exclu du dépôt Git) en renseignant vos paramètres :

```env
# Identification et exposition du service
APP_NAME=campusconnect-notification-service
EUREKA_APP_NAME=NOTIFICATION-SERVICE
SERVICE_PORT=8006
HOST_NAME=localhost
USE_HTTPS=false

# Découverte de services et Config Server (optionnels)
EUREKA_ENABLED=false
EUREKA_SERVER_URL=http://localhost:8761/eureka
CONFIG_SERVER_URL=
CONFIG_PROFILE=dev

# Configuration du canal EMAIL (ex. Brevo SMTP)
EMAIL_ENABLED=true
SMTP_HOST=smtp-relay.brevo.com
SMTP_PORT=587
SMTP_USERNAME=votre_identifiant_smtp
SMTP_PASSWORD=votre_cle_smtp_api
SMTP_FROM_EMAIL=expediteur_valide@exemple.com
SMTP_SENDER_NAME=CampusConnect
SMTP_USE_TLS=true

# Canaux secondaires (désactivés par défaut)
SMS_ENABLED=false
SMS_PROVIDER_URL=
SMS_API_KEY=
SMS_SENDER_ID=CampusConnect

WHATSAPP_ENABLED=false
WHATSAPP_API_URL=
WHATSAPP_ACCESS_TOKEN=
WHATSAPP_PHONE_NUMBER_ID=
```

> **Remarque sur la délivrabilité :** L'adresse renseignée dans `SMTP_FROM_EMAIL` doit être vérifiée auprès de votre fournisseur SMTP. Sur certaines boîtes professionnelles ou institutionnelles, des filtres anti-spam stricts ou des politiques DMARC/SPF peuvent bloquer ou retarder des messages envoyés depuis des adresses freemail (`@gmail.com`, etc.) via un relais tiers.

---

## Installation et exécution locale

### 1. Créer et activer l'environnement virtuel

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Installer les dépendances

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Lancer l'application FastAPI

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8006 --reload
```

Une fois le service démarré :
- **Documentation Swagger UI** : `http://localhost:8006/docs`
- **Schéma OpenAPI** : `http://localhost:8006/openapi.json`
- **Vérification de santé** : `http://localhost:8006/health`

---

## Endpoints et exemples d'utilisation

### Vérifier l'état du service

```bash
curl -s http://localhost:8006/health
```

### Envoyer une notification par e-mail

```bash
curl -X POST "http://localhost:8006/api/notifications/send" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{
    "channel": "EMAIL",
    "recipient": "utilisateur@exemple.com",
    "recipient_name": "Utilisateur CampusConnect",
    "event_type": "NOTIFICATION_ACCOUNT",
    "subject": "Notification CampusConnect",
    "message": "Bonjour, ceci est une notification envoyée par le service CampusConnect.",
    "metadata": {
      "service": "campusconnect-notification-service",
      "environnement": "local"
    }
  }'
```

---

## Tests unitaires et d'intégration

Pour exécuter l'ensemble des tests automatisés :

```bash
pytest -v
```

---

## Conteneurisation avec Docker

Lorsque le réseau est stable et que vous souhaitez exécuter le service dans un conteneur :

```bash
docker compose up --build -d
docker compose ps
```

Commandes utiles de gestion :

```bash
docker compose logs -f --tail=50
docker compose down
```

---

## Sécurité et bonnes pratiques

- Ne versionnez jamais le fichier `.env`, les clés SMTP/API ou les fichiers d'identifiants (`serviceAccountKey.json`, etc.).
- Vérifiez systématiquement `git status` avant d'effectuer un `git add` et un `git push`.
- Conservez les tests (`pytest -v`) à jour lors de l'ajout de nouveaux canaux ou cas d'utilisation.