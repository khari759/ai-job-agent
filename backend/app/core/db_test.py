
from sqlalchemy import text

from app.core.database import engine


def test_database_connection():

    try:
        with engine.connect() as connection:

            result = connection.execute(
                text("SELECT version()")
            )

            print("Database connected successfully!")
            print(result.scalar())

    except Exception as exc:

        print("Database connection failed:")
        print(str(exc))


if __name__ == "__main__":
    test_database_connection()
