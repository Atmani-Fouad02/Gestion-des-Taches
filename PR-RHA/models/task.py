from datetime import datetime
from typing import Optional
from enum import Enum

class Priority(Enum):
    LOW = "faible"
    MEDIUM = "moyenne"
    HIGH = "haute"

class Task:
    def __init__(
        self,
        name: str,
        description: str,
        due_date: datetime,
        priority: Priority,
        category: str,
        user_id: str,
        created_at: Optional[datetime] = None,
        _id: Optional[str] = None,
    ):
        self._id = _id,
        self.name = name,
        self.description = description,
        self.due_date = due_date,
        self.priority = priority,
        self.category = category,
        self.user_id = user_id,
        self.created_at = created_at or datetime.now()

    def to_dict(self, include_id=True) -> dict:
        task_dict = {
            "name": self.name,
            "description": self.description,
            "due_date": self.due_date,
            "priority": self.priority.value,
            "category": self.category,
            "user_id": self.user_id,
            "created_at": self.created_at
        }
        
        # Ajouter l'ID seulement si demandé et s'il existe
        if include_id and self._id is not None:
            task_dict["_id"] = self._id
            
        return task_dict

    @staticmethod
    def from_dict(data: dict) -> 'Task':
        return Task(
            name=data["name"],
            description=data["description"],
            due_date=data["due_date"],
            priority=Priority(data["priority"]),
            category=data["category"],
            user_id=data["user_id"],
            created_at=data["created_at"],
            _id=str(data["_id"]) if "_id" in data else None
        )

    def __str__(self) -> str:
        return f"Tâche: {self.name} (Priorité: {self.priority.value})"