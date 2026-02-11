import sys, os
sys.path.append(os.path.dirname(__file__))

from app.database import Base, engine
from app.models import Course, Assignment

print("Creating database tables...")
Base.metadata.create_all(bind=engine)
print("✅ Tables created successfully!")

