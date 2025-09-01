from typing import Optional, Dict, Any, Tuple
import os
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError, DuplicateKeyError
from pymongo.collection import Collection
import hashlib
import uuid
from datetime import datetime
import logging
from tkinter import messagebox

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename='auth.log'
)
logger = logging.getLogger('auth')

# Chargement des variables d'environnement
load_dotenv()

class AuthResult:
    """Classe pour représenter le résultat d'une opération d'authentification"""
    def __init__(self, success: bool, message: str = "", data: Any = None):
        self.success = success
        self.message = message
        self.data = data

class AuthManager:
    """Gestionnaire d'authentification pour l'application"""
    
    def __init__(self):
        """Initialise la connexion à la base de données MongoDB"""
        try:
            # Connexion à MongoDB avec un timeout court
            self.client = MongoClient(
                os.getenv('MONGODB_URI', 'mongodb://localhost:27017/'),
                serverSelectionTimeoutMS=2000  # 2 secondes de timeout
            )
            # Tester la connexion
            self.client.admin.command('ping')
            
            self.db = self.client[os.getenv('DB_NAME', 'task_manager')]
            self.users: Collection = self.db.users
            
            # Créer un index unique sur le nom d'utilisateur
            self.users.create_index("username", unique=True)
            
            logger.info("Connexion à MongoDB établie avec succès")
            
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"Erreur de connexion à MongoDB: {str(e)}")
            messagebox.showerror(
                "Erreur de connexion",
                "Impossible de se connecter à MongoDB. Veuillez vérifier que :\n\n"
                "1. MongoDB est installé sur votre machine\n"
                "2. Le service MongoDB est démarré\n"
                "3. MongoDB est accessible sur localhost:27017\n\n"
                "Instructions d'installation :\n"
                "1. Téléchargez MongoDB Community Server\n"
                "2. Installez-le avec l'option 'Install as a Service'\n"
                "3. Redémarrez l'application"
            )
            raise

    def _hash_password(self, password: str, salt: str) -> str:
        """
        Hash le mot de passe avec un sel pour le stockage sécurisé
        
        Args:
            password: Le mot de passe en clair
            salt: Le sel unique pour ce mot de passe
            
        Returns:
            Le mot de passe hashé
        """
        return hashlib.sha256((password + salt).encode()).hexdigest()
    
    def _validate_credentials(self, username: str, password: str) -> Tuple[bool, str]:
        """
        Valide les informations d'identification fournies
        
        Args:
            username: Le nom d'utilisateur à valider
            password: Le mot de passe à valider
            
        Returns:
            Un tuple (valide, message d'erreur)
        """
        # Vérifier si le nom d'utilisateur est vide
        if not username.strip():
            return False, "Le nom d'utilisateur ne peut pas être vide"
            
        # Vérifier si le mot de passe est vide
        if not password.strip():
            return False, "Le mot de passe ne peut pas être vide"
            
        # Vérifier la longueur du nom d'utilisateur
        if len(username) < 3:
            return False, "Le nom d'utilisateur doit contenir au moins 3 caractères"
            
        # Vérifier la longueur du mot de passe
        if len(password) < 6:
            return False, "Le mot de passe doit contenir au moins 6 caractères"
            
        return True, ""

    def register(self, username: str, password: str) -> AuthResult:
        """
        Enregistre un nouvel utilisateur dans la base de données
        
        Args:
            username: Le nom d'utilisateur pour le nouvel utilisateur
            password: Le mot de passe pour le nouvel utilisateur
            
        Returns:
            Un objet AuthResult indiquant le succès ou l'échec de l'opération
        """
        try:
            # Valider les informations d'identification
            valid, message = self._validate_credentials(username, password)
            if not valid:
                return AuthResult(False, message)

            # Créer un sel unique pour ce mot de passe
            salt = str(uuid.uuid4())
            
            # Créer le document utilisateur
            user_doc = {
                "username": username,
                "password": self._hash_password(password, salt),
                "salt": salt,
                "created_at": datetime.now(),
                "last_login": None
            }

            # Insérer l'utilisateur dans la base de données
            try:
                result = self.users.insert_one(user_doc)
                logger.info(f"Nouvel utilisateur créé: {username}")
                return AuthResult(True, "Inscription réussie", str(result.inserted_id))
            except DuplicateKeyError:
                # Cette exception peut se produire si un autre utilisateur avec le même nom
                # est créé entre la vérification et l'insertion (très rare)
                logger.warning(f"DuplicateKeyError pour: {username}")
                return AuthResult(False, "Ce nom d'utilisateur existe déjà. Veuillez en choisir un autre.")
            
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"Erreur de connexion lors de l'inscription: {str(e)}")
            return AuthResult(False, "Impossible de se connecter à la base de données. Veuillez vérifier que MongoDB est en cours d'exécution.")
        except Exception as e:
            logger.error(f"Erreur inattendue lors de l'inscription: {str(e)}")
            return AuthResult(False, f"Une erreur est survenue lors de l'inscription: {str(e)}")

    def login(self, username: str, password: str) -> AuthResult:
        """
        Authentifie un utilisateur et retourne son ID
        
        Args:
            username: Le nom d'utilisateur à authentifier
            password: Le mot de passe à vérifier
            
        Returns:
            Un objet AuthResult indiquant le succès ou l'échec de l'opération
        """
        try:
            # Valider les informations d'identification de base
            if not username.strip() or not password.strip():
                return AuthResult(False, "Veuillez remplir tous les champs")
                
            # Rechercher l'utilisateur dans la base de données
            user = self.users.find_one({"username": username})
            if not user:
                logger.warning(f"Tentative de connexion avec un nom d'utilisateur inexistant: {username}")
                return AuthResult(False, "Nom d'utilisateur ou mot de passe incorrect")

            # Vérifier le mot de passe
            if user["password"] != self._hash_password(password, user["salt"]):
                logger.warning(f"Tentative de connexion avec un mot de passe incorrect pour: {username}")
                return AuthResult(False, "Nom d'utilisateur ou mot de passe incorrect")

            # Mettre à jour la date de dernière connexion
            self.users.update_one(
                {"_id": user["_id"]},
                {"$set": {"last_login": datetime.now()}}
            )
            
            logger.info(f"Connexion réussie pour: {username}")
            return AuthResult(True, "Connexion réussie", str(user["_id"]))
            
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"Erreur de connexion lors de l'authentification: {str(e)}")
            return AuthResult(False, "Impossible de se connecter à la base de données. Veuillez vérifier que MongoDB est en cours d'exécution.")
        except Exception as e:
            logger.error(f"Erreur inattendue lors de l'authentification: {str(e)}")
            return AuthResult(False, f"Erreur lors de la connexion: {str(e)}")

    def get_user_info(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Récupère les informations d'un utilisateur par son ID
        
        Args:
            user_id: L'ID de l'utilisateur à récupérer
            
        Returns:
            Un dictionnaire contenant les informations de l'utilisateur ou None si non trouvé
        """
        try:
            user = self.users.find_one({"_id": user_id})
            if user:
                # Ne pas renvoyer les informations sensibles
                user.pop("password", None)
                user.pop("salt", None)
                return user
            return None
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des informations utilisateur: {str(e)}")
            return None

    def change_password(self, user_id: str, old_password: str, new_password: str) -> AuthResult:
        """
        Change le mot de passe d'un utilisateur
        
        Args:
            user_id: L'ID de l'utilisateur
            old_password: L'ancien mot de passe
            new_password: Le nouveau mot de passe
            
        Returns:
            Un objet AuthResult indiquant le succès ou l'échec de l'opération
        """
        try:
            # Vérifier si le nouveau mot de passe est valide
            if not new_password.strip():
                return AuthResult(False, "Le nouveau mot de passe ne peut pas être vide")
                
            if len(new_password) < 6:
                return AuthResult(False, "Le nouveau mot de passe doit contenir au moins 6 caractères")
            
            # Récupérer l'utilisateur
            user = self.users.find_one({"_id": user_id})
            if not user:
                logger.warning(f"Tentative de changement de mot de passe pour un utilisateur inexistant: {user_id}")
                return AuthResult(False, "Utilisateur non trouvé")

            # Vérifier l'ancien mot de passe
            if user["password"] != self._hash_password(old_password, user["salt"]):
                logger.warning(f"Tentative de changement de mot de passe avec un ancien mot de passe incorrect: {user_id}")
                return AuthResult(False, "Ancien mot de passe incorrect")

            # Créer un nouveau sel
            new_salt = str(uuid.uuid4())
            
            # Mettre à jour le mot de passe
            self.users.update_one(
                {"_id": user_id},
                {
                    "$set": {
                        "password": self._hash_password(new_password, new_salt),
                        "salt": new_salt,
                        "password_updated_at": datetime.now()
                    }
                }
            )
            
            logger.info(f"Mot de passe changé pour l'utilisateur: {user['username']}")
            return AuthResult(True, "Mot de passe modifié avec succès")
        except Exception as e:
            logger.error(f"Erreur lors du changement de mot de passe: {str(e)}")
            return AuthResult(False, f"Erreur lors du changement de mot de passe: {str(e)}")

    def delete_user(self, user_id: str, password: str) -> AuthResult:
        """
        Supprime un utilisateur après vérification du mot de passe
        
        Args:
            user_id: L'ID de l'utilisateur à supprimer
            password: Le mot de passe pour confirmation
            
        Returns:
            Un objet AuthResult indiquant le succès ou l'échec de l'opération
        """
        try:
            # Récupérer l'utilisateur
            user = self.users.find_one({"_id": user_id})
            if not user:
                return AuthResult(False, "Utilisateur non trouvé")

            # Vérifier le mot de passe
            if user["password"] != self._hash_password(password, user["salt"]):
                logger.warning(f"Tentative de suppression de compte avec un mot de passe incorrect: {user_id}")
                return AuthResult(False, "Mot de passe incorrect")

            # Supprimer l'utilisateur
            result = self.users.delete_one({"_id": user_id})
            if result.deleted_count > 0:
                logger.info(f"Utilisateur supprimé: {user['username']}")
                return AuthResult(True, "Compte supprimé avec succès")
            else:
                return AuthResult(False, "Échec de la suppression du compte")
        except Exception as e:
            logger.error(f"Erreur lors de la suppression de l'utilisateur: {str(e)}")
            return AuthResult(False, f"Erreur lors de la suppression du compte: {str(e)}")

    def close(self):
        """Ferme proprement la connexion à la base de données"""
        try:
            self.client.close()
            logger.info("Connexion à MongoDB fermée")
        except Exception as e:
            logger.error(f"Erreur lors de la fermeture de la connexion: {str(e)}")