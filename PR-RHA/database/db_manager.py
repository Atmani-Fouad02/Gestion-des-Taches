from typing import List, Optional
from datetime import datetime
import os
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.collection import Collection
from bson import ObjectId
from models.task import Task, Priority

load_dotenv()

class DatabaseManager:
    def __init__(self):
        self.client = MongoClient(os.getenv('MONGODB_URI', 'mongodb://localhost:27017/'))
        self.db = self.client[os.getenv('DB_NAME', 'task_manager')]
        self.tasks: Collection = self.db.tasks

    def add_task(self, task: Task) -> bool:
        try:
            # Vérification du nombre de tâches
            user_task_count = self.tasks.count_documents({"user_id": task.user_id})
            MAX_TASKS = 10  # Augmentation de la limite à 10 tâches
            if user_task_count >= MAX_TASKS:
                raise Exception(f"Limite de {MAX_TASKS} tâches atteinte pour cet utilisateur")

            # Utiliser to_dict avec include_id=False pour éviter les conflits avec l'ID
            task_dict = task.to_dict(include_id=False)
                
            result = self.tasks.insert_one(task_dict)
            return result.inserted_id is not None
        except Exception as e:
            print(f"Erreur lors de l'ajout de la tâche: {e}")
            return False

    def get_tasks(self, user_id: str) -> List[Task]:
        try:
            tasks_data = self.tasks.find({"user_id": user_id})
            return [Task.from_dict(task) for task in tasks_data]
        except Exception as e:
            print(f"Erreur lors de la récupération des tâches: {e}")
            return []

    def update_task(self, task_id: str, updated_task: Task) -> bool:
        try:
            print(f"Tentative de mise à jour de la tâche avec ID: {task_id}")
            print(f"Type de l'ID: {type(task_id)}")
            
            # Convertir l'ID en ObjectId si c'est une chaîne de caractères
            if isinstance(task_id, str):
                try:
                    print(f"Conversion de l'ID {task_id} en ObjectId")
                    task_id = ObjectId(task_id)
                    print(f"ID converti avec succès: {task_id}")
                except Exception as e:
                    print(f"Erreur lors de la conversion de l'ID: {e}")
                    # Si l'ID n'est pas un ObjectId valide, essayer de trouver la tâche par son ID sous forme de chaîne
                    print("Tentative de recherche par ID sous forme de chaîne...")
                    existing_task = self.tasks.find_one({"_id": task_id})
                    if not existing_task:
                        print("Aucune tâche trouvée avec l'ID sous forme de chaîne")
                        return False
                    
            # Utiliser to_dict avec include_id=False pour éviter les conflits avec l'ID
            task_dict = updated_task.to_dict(include_id=False)
            print(f"Dictionnaire de tâche sans ID: {task_dict}")
                
            # Vérifier si la tâche existe
            existing_task = self.tasks.find_one({"_id": task_id})
            if not existing_task:
                print(f"Aucune tâche trouvée avec l'ID: {task_id}")
                # Essayer une dernière approche: rechercher par nom et user_id
                if "name" in task_dict and "user_id" in task_dict:
                    print(f"Recherche par nom et user_id: {task_dict['name']}, {task_dict['user_id']}")
                    existing_task = self.tasks.find_one({"name": task_dict["name"], "user_id": task_dict["user_id"]})
                    if existing_task:
                        task_id = existing_task["_id"]
                        print(f"Tâche trouvée avec l'ID: {task_id}")
                    else:
                        print("Aucune tâche trouvée avec ce nom et cet user_id")
                        return False
                else:
                    return False
            else:
                print(f"Tâche existante trouvée: {existing_task}")
                
            # Conserver certaines valeurs importantes de la tâche existante
            if "created_at" not in task_dict and "created_at" in existing_task:
                task_dict["created_at"] = existing_task["created_at"]
                
            result = self.tasks.update_one(
                {"_id": task_id},
                {"$set": task_dict}
            )
            print(f"Résultat de la mise à jour: {result.modified_count} document(s) modifié(s)")
            return result.modified_count > 0 or result.matched_count > 0  # Considérer comme succès même si aucune modification n'a été faite
        except Exception as e:
            print(f"Erreur lors de la mise à jour de la tâche: {e}")
            import traceback
            traceback.print_exc()
            return False

    def delete_task(self, task_id: str) -> bool:
        try:
            # Convertir l'ID en ObjectId si c'est une chaîne de caractères
            if isinstance(task_id, str):
                try:
                    task_id = ObjectId(task_id)
                except Exception as e:
                    print(f"Erreur lors de la conversion de l'ID: {e}")
                    return False
                    
            result = self.tasks.delete_one({"_id": task_id})
            return result.deleted_count > 0
        except Exception as e:
            print(f"Erreur lors de la suppression de la tâche: {e}")
            return False

    def search_tasks(self, user_id: str, criteria: dict) -> List[Task]:
        try:
            query = {"user_id": user_id}
            if "name" in criteria:
                query["name"] = {"$regex": criteria["name"], "$options": "i"}
            if "priority" in criteria:
                query["priority"] = criteria["priority"]
            if "category" in criteria:
                query["category"] = criteria["category"]

            tasks_data = self.tasks.find(query)
            return [Task.from_dict(task) for task in tasks_data]
        except Exception as e:
            print(f"Erreur lors de la recherche des tâches: {e}")
            return []

    def get_upcoming_tasks(self, user_id: str, days: int = 3) -> List[Task]:
        try:
            current_date = datetime.now()
            future_date = current_date.replace(day=current_date.day + days)
            
            tasks_data = self.tasks.find({
                "user_id": user_id,
                "due_date": {
                    "$gte": current_date,
                    "$lte": future_date
                }
            })
            return [Task.from_dict(task) for task in tasks_data]
        except Exception as e:
            print(f"Erreur lors de la récupération des tâches à venir: {e}")
            return []

    def get_late_tasks(self, user_id: str) -> List[Task]:
        """Récupère les tâches en retard (date d'échéance dépassée)"""
        try:
            current_date = datetime.now()
            
            tasks_data = self.tasks.find({
                "user_id": user_id,
                "due_date": {
                    "$lt": current_date
                }
            })
            return [Task.from_dict(task) for task in tasks_data]
        except Exception as e:
            print(f"Erreur lors de la récupération des tâches en retard: {e}")
            return []
            
    def get_recent_activities(self, user_id: str, limit: int = 10) -> List[dict]:
        """Récupère les activités récentes (ajout/modification de tâches)"""
        try:
            # Récupérer les tâches les plus récemment créées ou modifiées
            tasks_data = self.tasks.find(
                {"user_id": user_id}
            ).sort("created_at", -1).limit(limit)
            
            activities = []
            for task in tasks_data:
                task_obj = Task.from_dict(task)
                # Déterminer si c'est une création ou une modification
                # (Simplification: si created_at est proche de la date actuelle, c'est une création)
                current_time = datetime.now()
                time_diff = (current_time - task_obj.created_at).total_seconds() / 3600  # différence en heures
                
                if time_diff < 24:  # Si créée dans les dernières 24 heures
                    action = "Création"
                else:
                    action = "Modification"
                
                activities.append({
                    "date": task_obj.created_at,
                    "action": action,
                    "task_name": task_obj.name
                })
            
            return activities
        except Exception as e:
            print(f"Erreur lors de la récupération des activités récentes: {e}")
            return []

    def close(self):
        self.client.close()