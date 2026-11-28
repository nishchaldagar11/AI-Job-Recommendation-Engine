
from database.connection import engine
from database.models import Base

def create_tables():
    Base.metadata.create_all(bind=engine)
    print("All database tables created successfully!")

if __name__ == "__main__":
    create_tables()
