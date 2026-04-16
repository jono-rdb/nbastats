from app.db import engine, Base
import app.models  # noqa: registers all models

Base.metadata.create_all(bind=engine)
print("Tables created.")
