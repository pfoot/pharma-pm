from sqlalchemy.orm import Session
from .database import SessionLocal, engine
from . import models, schemas, crud
from passlib.context import CryptContext

# Create tables if not exist (though main.py does this)
models.Base.metadata.create_all(bind=engine)

db = SessionLocal()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def seed():
    # 1. Create Users
    if not db.query(models.User).filter(models.User.email == "pm@pharma.com").first():
        print("Creating PM user...")
        pm_user = models.User(
            email="pm@pharma.com",
            hashed_password=pwd_context.hash("password"),
            full_name="Dr. PM Kim",
            role=models.UserRole.PM
        )
        db.add(pm_user)
        db.commit()
        db.refresh(pm_user)
    else:
        print("PM user already exists.")
        pm_user = db.query(models.User).filter(models.User.email == "pm@pharma.com").first()

    # 2. Create Projects
    if not db.query(models.Project).filter(models.Project.name == "Cancer Immunotherapy X").first():
        print("Creating Project X...")
        p1 = models.Project(
            name="Cancer Immunotherapy X", 
            description="Developing a new PD-1 inhibitor.", 
            status=models.ProjectStatus.ACTIVE, 
            phase=models.ProjectPhase.PRECLINICAL, 
            traffic_light=models.TrafficLight.GREEN,
            owner_id=pm_user.id
        )
        db.add(p1)
        db.commit()
    
    if not db.query(models.Project).filter(models.Project.name == "Alzheimer Target Alpha").first():
        print("Creating Project Alpha...")
        p2 = models.Project(
            name="Alzheimer Target Alpha", 
            description="Small molecule inhibitor for Tau aggregation.", 
            status=models.ProjectStatus.ACTIVE, 
            phase=models.ProjectPhase.DISCOVERY, 
            traffic_light=models.TrafficLight.YELLOW,
            owner_id=pm_user.id
        )
        db.add(p2)
        db.commit()

    print("Seeding complete.")
    db.close()

if __name__ == "__main__":
    seed()
