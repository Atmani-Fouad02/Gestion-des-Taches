from typing import Optional
import os
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError, DuplicateKeyError
from pymongo.collection import Collection
import hashlib
import uuid
from datetime import datetime
from tkinter import messagebox

# Chargement des variables d'environnement
load_dotenv()

class AuthManager:
    def __init__(self):
        try:
            # Connexion à MongoDB avec un timeout plus court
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
            
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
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
        """Hash le mot de passe avec un sel"""
        return hashlib.sha256((password + salt).encode()).hexdigest()

    def register(self, username: str, password: str) -> bool:
        """Enregistre un nouvel utilisateur"""
        try:
            # Vérifier si le nom d'utilisateur est vide
            if not username.strip():
                messagebox.showerror("Erreur", "Le nom d'utilisateur ne peut pas être vide")
                return False

            # Vérifier si le mot de passe est vide
            if not password.strip():
                messagebox.showerror("Erreur", "Le mot de passe ne peut pas être vide")
                return False

            # Vérifier si l'utilisateur existe déjà
            existing_user = self.users.find_one({"username": username})
            if existing_user:
                messagebox.showerror(
                    "Erreur",
                    "Ce nom d'utilisateur existe déjà.\nVeuillez en choisir un autre."
                )
                return False

            # Créer un sel unique
            salt = str(uuid.uuid4())
            
            # Créer le document utilisateur
            user_doc = {
                "username": username,
                "password": self._hash_password(password, salt),
                "salt": salt,
                "created_at": datetime.now()
            }

            # Insérer l'utilisateur
            try:
                self.users.insert_one(user_doc)
                return True
            except DuplicateKeyError:
                messagebox.showerror(
                    "Erreur",
                    "Ce nom d'utilisateur existe déjà.\nVeuillez en choisir un autre."
                )
                return False
            
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            messagebox.showerror(
                "Erreur de connexion",
                "Impossible de se connecter à la base de données.\n"
                "Veuillez vérifier que MongoDB est en cours d'exécution."
            )
            return False
        except Exception as e:
            messagebox.showerror(
                "Erreur",
                f"Une erreur est survenue lors de l'inscription:\n{str(e)}"
            )
            return False

    def login(self, username: str, password: str) -> Optional[str]:
        """Authentifie un utilisateur et retourne son ID"""
        try:
            user = self.users.find_one({"username": username})
            if not user:
                return None

            # Vérifier le mot de passe
            if user["password"] != self._hash_password(password, user["salt"]):
                return None

            return str(user["_id"])
            
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            messagebox.showerror(
                "Erreur de connexion",
                "Impossible de se connecter à la base de données.\n"
                "Veuillez vérifier que MongoDB est en cours d'exécution."
            )
            return None
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la connexion: {str(e)}")
            return None

    def change_password(self, user_id: str, old_password: str, new_password: str) -> bool:
        """Change le mot de passe d'un utilisateur"""
        try:
            user = self.users.find_one({"_id": user_id})
            if not user:
                return False

            # Vérifier l'ancien mot de passe
            if user["password"] != self._hash_password(old_password, user["salt"]):
                return False

            # Créer un nouveau sel
            new_salt = str(uuid.uuid4())
            
            # Mettre à jour le mot de passe
            self.users.update_one(
                {"_id": user_id},
                {
                    "$set": {
                        "password": self._hash_password(new_password, new_salt),
                        "salt": new_salt
                    }
                }
            )
            return True
        except Exception as e:
            print(f"Erreur lors du changement de mot de passe: {e}")
            return False

    def delete_user(self, user_id: str) -> bool:
        """Supprime un utilisateur"""
        try:
            result = self.users.delete_one({"_id": user_id})
            return result.deleted_count > 0
        except Exception as e:
            print(f"Erreur lors de la suppression de l'utilisateur: {e}")
            return False

    def close(self):
        """Ferme la connexion à la base de données"""
        try:
            self.client.close()
        except:
            pass 