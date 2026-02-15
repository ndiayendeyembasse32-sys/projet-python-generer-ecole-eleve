from pydantic import BaseModel, Field
from typing import List, Optional
from uuid import uuid4

# --- MODELES DE DONNÉES (La structure) ---

class StudentInput(BaseModel):
    """Ce modèle sert à la création : l'utilisateur n'envoie pas l'ID ni les notes."""
    first_name: str
    last_name: str
    age: int

class Student(StudentInput):
    """Ce modèle est l'étudiant complet en base de données."""
    id: str = Field(default_factory=lambda: str(uuid4()))  # Génère un ID unique auto
    grades: List[float] = []  # Liste de notes vide par défaut
    class_id: Optional[str] = None  # Pas de classe au début

    def calculate_average(self):
        """Méthode interne pour calculer la moyenne"""
        if not self.grades:
            return 0.0
        return round(sum(self.grades) / len(self.grades), 2)

class Classroom(BaseModel):
    """L'objet Classe"""
    id: str
    name: str  # Ex: "Master 1 Réseaux"
    student_ids: List[str] = []  # Liste des IDs des étudiants inscrits