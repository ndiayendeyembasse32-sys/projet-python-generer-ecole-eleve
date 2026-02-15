from fastapi import FastAPI, HTTPException, status
from typing import List, Dict
from models import Student, StudentInput, Classroom

app = FastAPI(
    title="Système de Gestion Scolaire (SGS)",
    description="API pour la gestion des étudiants, des classes et des notes.",
    version="1.0.0"
)

# --- Base de données simulée (En mémoire) ---
students_db: Dict[str, Student] = {}
classrooms_db: Dict[str, Classroom] = {}


# --- Routes : Gestion des Classes ---

@app.post("/classes", response_model=Classroom, status_code=status.HTTP_201_CREATED, tags=["Classes"])
def create_classroom(class_id: str, name: str):
    """Créer une nouvelle classe."""
    if class_id in classrooms_db:
        raise HTTPException(status_code=400, detail="Une classe avec cet ID existe déjà.")

    new_class = Classroom(id=class_id, name=name)
    classrooms_db[class_id] = new_class
    return new_class


@app.get("/classes", response_model=List[Classroom], tags=["Classes"])
def get_all_classes():
    """Lister toutes les classes."""
    return list(classrooms_db.values())


@app.get("/classes/{class_id}", tags=["Classes"])
def get_class_details(class_id: str):
    """Afficher les détails d'une classe (avec moyenne et liste des élèves)."""
    if class_id not in classrooms_db:
        raise HTTPException(status_code=404, detail="Classe introuvable.")

    classroom = classrooms_db[class_id]
    # Récupérer les objets étudiants complets
    students_in_class = [students_db[s_id] for s_id in classroom.student_ids if s_id in students_db]

    # Bonus : Calcul de la moyenne de la classe
    total_avg = 0
    if students_in_class:
        averages = [s.calculate_average() for s in students_in_class]
        total_avg = sum(averages) / len(averages)

    return {
        "info": classroom,
        "student_count": len(students_in_class),
        "class_average": round(total_avg, 2),
        "students": students_in_class
    }


@app.delete("/classes/{class_id}", tags=["Classes"])
def delete_classroom(class_id: str):
    """Supprimer une classe."""
    if class_id not in classrooms_db:
        raise HTTPException(status_code=404, detail="Classe introuvable.")

    # Désinscrire les étudiants de cette classe
    for s_id in classrooms_db[class_id].student_ids:
        if s_id in students_db:
            students_db[s_id].class_id = None

    del classrooms_db[class_id]
    return {"message": "Classe supprimée avec succès."}


# --- Routes : Gestion des Étudiants ---

@app.post("/students", response_model=Student, status_code=status.HTTP_201_CREATED, tags=["Étudiants"])
def create_student(student: StudentInput):
    """Inscrire un nouvel étudiant."""
    new_student = Student(**student.model_dump())
    students_db[new_student.id] = new_student
    return new_student


@app.get("/students/{student_id}", response_model=Student, tags=["Étudiants"])
def get_student(student_id: str):
    """Récupérer un étudiant par son ID."""
    if student_id not in students_db:
        raise HTTPException(status_code=404, detail="Étudiant introuvable.")
    return students_db[student_id]


@app.post("/students/{student_id}/grades", tags=["Notes & Moyennes"])
def add_grade(student_id: str, grade: float):
    """Ajouter une note à un étudiant."""
    if student_id not in students_db:
        raise HTTPException(status_code=404, detail="Étudiant introuvable.")

    if grade < 0 or grade > 20:
        raise HTTPException(status_code=400, detail="La note doit être entre 0 et 20.")

    students_db[student_id].grades.append(grade)
    return {
        "message": "Note ajoutée",
        "new_average": students_db[student_id].calculate_average()
    }


@app.put("/classes/{class_id}/students/{student_id}", tags=["Gestion"])
def add_student_to_class(class_id: str, student_id: str):
    """Ajouter un étudiant à une classe."""
    if class_id not in classrooms_db:
        raise HTTPException(status_code=404, detail="Classe introuvable.")
    if student_id not in students_db:
        raise HTTPException(status_code=404, detail="Étudiant introuvable.")

    student = students_db[student_id]
    classroom = classrooms_db[class_id]

    # Retirer de l'ancienne classe si nécessaire
    if student.class_id and student.class_id != class_id:
        old_class = classrooms_db.get(student.class_id)
        if old_class and student_id in old_class.student_ids:
            old_class.student_ids.remove(student_id)

    # Ajouter à la nouvelle
    if student_id not in classroom.student_ids:
        classroom.student_ids.append(student_id)
        student.class_id = class_id

    return {"message": f"Étudiant {student.first_name} ajouté à la classe {classroom.name}"}