"""
Seed script: Migrates existing patient.json data into the SQLite database.

Usage:
    python seed.py

Safe to run multiple times — skips patients that already exist.
"""

import json
import sys
from app.database import SessionLocal, engine, Base
from app.models import Patient, GenderEnum


def seed():
    """Load patient.json and insert records into the database."""

    # Ensure tables exist
    Base.metadata.create_all(bind=engine)

    try:
        with open("patient.json", "r") as f:
            data = json.load(f)
    except FileNotFoundError:
        print("[ERROR] patient.json not found. Nothing to seed.")
        sys.exit(1)

    db = SessionLocal()
    created = 0
    skipped = 0

    try:
        for patient_id, record in data.items():
            # Check if already exists
            existing = db.query(Patient).filter(Patient.id == patient_id).first()
            if existing:
                print(f"  [SKIP] {patient_id} ({record.get('name', '?')}) -- already exists, skipping")
                skipped += 1
                continue

            # Normalize gender to lowercase enum value
            raw_gender = record.get("gender", "other").lower()
            if raw_gender not in ("male", "female", "other"):
                raw_gender = "other"

            patient = Patient(
                id=patient_id,
                name=record["name"],
                city=record["city"],
                age=record["age"],
                gender=GenderEnum(raw_gender),
                height=record["height"],
                weight=record["weight"],
            )
            db.add(patient)
            created += 1
            print(f"  [OK] {patient_id} ({record['name']}) -- inserted")

        db.commit()
        print(f"\n[DONE] Seeding complete: {created} created, {skipped} skipped.")

    except Exception as e:
        db.rollback()
        print(f"[ERROR] Error during seeding: {e}")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    print("[SEED] Seeding database from patient.json...\n")
    seed()
