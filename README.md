# Gestionnaire de Tâches

Une application de gestion de tâches développée en Python avec MongoDB et Tkinter.

## Prérequis

- Python 3.8 ou supérieur
- MongoDB Compass (dernière version)
- pip (gestionnaire de paquets Python)

## Installation

1. Clonez ce dépôt :

```bash
git clone [URL_DU_REPO]
cd task-manager
```

2. Installez les dépendances :

```bash
pip install -r requirements.txt
```

3. Assurez-vous que MongoDB est en cours d'exécution sur votre machine locale.

## Configuration

1. Créez un fichier `.env` à la racine du projet avec les informations de connexion MongoDB :

```
MONGODB_URI=mongodb://localhost:27017/
DB_NAME=task_manager
```

## Utilisation

1. Lancez l'application :

```bash
python main.py
```

2. Connectez-vous avec vos identifiants ou créez un nouveau compte.

## Fonctionnalités

- Ajout, modification et suppression de tâches
- Recherche de tâches par nom ou priorité
- Affichage des tâches dans un tableau
- Notifications pour les tâches à échéance proche
- Export des tâches en PDF
- Authentification utilisateur

## Structure du Projet

```
task-manager/
├── main.py              # Point d'entrée de l'application
├── database/           # Gestion de la base de données
│   └── db_manager.py
├── models/            # Modèles de données
│   └── task.py
├── views/            # Interface utilisateur
│   ├── main_window.py
│   └── components/
├── utils/            # Utilitaires
│   ├── auth.py
│   └── export.py
└── requirements.txt  # Dépendances du projet
```

## Contribution

Les contributions sont les bienvenues ! N'hésitez pas à ouvrir une issue ou à soumettre une pull request.

## Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.
