from sqlalchemy import text

from app.database import Base, engine
from app.models import Article, Chunk, Document


def init_database():
    with engine.connect() as connection:
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
        connection.commit()

    Base.metadata.create_all(bind=engine)

    print("Base de données initialisée avec succès.")


if __name__ == "__main__":
    init_database()