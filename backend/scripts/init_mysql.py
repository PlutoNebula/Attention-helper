from app.core.database import check_database_connection, init_database


def main() -> None:
    check_database_connection()
    init_database()
    print("MySQL schema initialized successfully.")


if __name__ == "__main__":
    main()
