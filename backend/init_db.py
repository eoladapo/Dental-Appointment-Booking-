"""
Database initialization script.
Creates tables and seeds initial data from CSV.
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from backend.database import engine, AsyncSessionLocal
from backend.models.base import Base
from backend.models import User, Doctor, Patient, Appointment, Specialization
from backend.core.security import get_password_hash
import pandas as pd
from datetime import datetime


async def create_tables():
    """Create all database tables."""
    print("Creating database tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Tables created successfully!")


async def seed_specializations():
    """Seed specializations table."""
    print("\nSeeding specializations...")
    
    specializations_data = [
        {"name": "general_dentist", "description": "General dental care and check-ups"},
        {"name": "oral_surgeon", "description": "Surgical procedures of the mouth and jaw"},
        {"name": "orthodontist", "description": "Teeth alignment and braces"},
        {"name": "cosmetic_dentist", "description": "Aesthetic dental procedures"},
        {"name": "prosthodontist", "description": "Dental prosthetics and implants"},
        {"name": "pediatric_dentist", "description": "Dental care for children"},
        {"name": "emergency_dentist", "description": "Emergency dental services"},
    ]
    
    async with AsyncSessionLocal() as session:
        for spec_data in specializations_data:
            # Check if exists
            result = await session.execute(
                select(Specialization).where(Specialization.name == spec_data["name"])
            )
            if not result.scalar_one_or_none():
                spec = Specialization(**spec_data)
                session.add(spec)
        
        await session.commit()
    
    print(f"✅ Seeded {len(specializations_data)} specializations!")


async def seed_admin_user():
    """Create a default admin user."""
    print("\nCreating admin user...")
    
    async with AsyncSessionLocal() as session:
        # Check if admin exists
        result = await session.execute(
            select(User).where(User.username == "admin")
        )
        
        if not result.scalar_one_or_none():
            admin = User(
                username="admin",
                email="admin@dental.com",
                hashed_password=get_password_hash("admin123"),
                full_name="System Administrator",
                is_active=True,
                is_superuser=True
            )
            session.add(admin)
            await session.commit()
            print("✅ Admin user created!")
            print("   Username: admin")
            print("   Password: admin123")
            print("   ⚠️  CHANGE THIS PASSWORD IN PRODUCTION!")
        else:
            print("ℹ️  Admin user already exists")


async def migrate_csv_data():
    """Migrate data from CSV to database."""
    csv_path = Path(__file__).parent.parent / "doctor_availability.csv"
    
    if not csv_path.exists():
        print("\nℹ️  No CSV file found, skipping data migration")
        return
    
    print(f"\nMigrating data from {csv_path.name}...")
    
    # Read CSV
    df = pd.read_csv(csv_path)
    df.columns = df.columns.str.strip()
    df["date_slot"] = pd.to_datetime(df["date_slot"], format="mixed", dayfirst=False)
    df["doctor_name"] = df["doctor_name"].str.lower().str.strip()
    df["specialization"] = df["specialization"].str.lower().str.strip()
    df["is_available"] = df["is_available"].astype(str).str.upper() == "TRUE"
    df["patient_to_attend"] = df["patient_to_attend"].astype(str).str.strip().str.replace(r"\.0$", "", regex=True)
    
    async with AsyncSessionLocal() as session:
        # Get specializations
        result = await session.execute(select(Specialization))
        specializations = {s.name: s for s in result.scalars().all()}
        
        # Create doctors
        doctors = {}
        unique_doctors = df[["doctor_name", "specialization"]].drop_duplicates()
        
        print(f"Creating {len(unique_doctors)} doctors...")
        for _, row in unique_doctors.iterrows():
            doctor_name = row["doctor_name"]
            spec_name = row["specialization"]
            
            # Check if doctor exists
            result = await session.execute(
                select(Doctor).where(Doctor.name == doctor_name)
            )
            doctor = result.scalar_one_or_none()
            
            if not doctor:
                spec = specializations.get(spec_name)
                if spec:
                    doctor = Doctor(
                        name=doctor_name,
                        specialization_id=spec.id
                    )
                    session.add(doctor)
                    await session.flush()
            
            if doctor:
                doctors[doctor_name] = doctor
        
        await session.commit()
        print(f"✅ Created/found {len(doctors)} doctors")
        
        # Create patients
        patients = {}
        # Filter out nan values and empty strings
        valid_patients = df[
            (df["patient_to_attend"] != "nan") & 
            (df["patient_to_attend"].notna()) &
            (df["patient_to_attend"] != "")
        ]["patient_to_attend"].unique()
        
        print(f"Creating {len(valid_patients)} patients...")
        for patient_id in valid_patients:
            if not patient_id or pd.isna(patient_id):
                continue
            
            # Convert to string
            patient_id = str(patient_id).strip()
            
            # Check if patient exists
            result = await session.execute(
                select(Patient).where(Patient.patient_id == patient_id)
            )
            patient = result.scalar_one_or_none()
            
            if not patient:
                patient = Patient(
                    patient_id=patient_id,
                    name=f"Patient {patient_id}"
                )
                session.add(patient)
                await session.flush()
            
            patients[patient_id] = patient
        
        await session.commit()
        print(f"✅ Created/found {len(patients)} patients")
        
        # Create appointments
        print(f"Creating {len(df)} appointment slots...")
        created = 0
        
        for _, row in df.iterrows():
            doctor = doctors.get(row["doctor_name"])
            if not doctor:
                continue
            
            # Check if appointment exists
            result = await session.execute(
                select(Appointment).where(
                    Appointment.doctor_id == doctor.id,
                    Appointment.date_slot == row["date_slot"]
                )
            )
            
            if not result.scalar_one_or_none():
                patient_id_str = row["patient_to_attend"]
                # Check if patient_id is valid
                patient = None
                if patient_id_str and patient_id_str != "nan" and pd.notna(patient_id_str):
                    patient = patients.get(str(patient_id_str).strip())
                
                appointment = Appointment(
                    date_slot=row["date_slot"],
                    doctor_id=doctor.id,
                    patient_id=patient.id if patient else None,
                    is_available=row["is_available"]
                )
                session.add(appointment)
                created += 1
        
        await session.commit()
        print(f"✅ Created {created} appointment slots")


async def main():
    """Main initialization function."""
    print("=" * 60)
    print("DATABASE INITIALIZATION")
    print("=" * 60)
    
    try:
        # Create tables
        await create_tables()
        
        # Seed data
        await seed_specializations()
        await seed_admin_user()
        await migrate_csv_data()
        
        print("\n" + "=" * 60)
        print("✅ DATABASE INITIALIZATION COMPLETE!")
        print("=" * 60)
        print("\n🚀 You can now start the API server:")
        print("   uvicorn backend.main:app --reload")
        print("\n📚 API Documentation:")
        print("   http://localhost:8000/docs")
        
    except Exception as e:
        print(f"\n❌ Error during initialization: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
