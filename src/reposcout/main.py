import logging

from bson import ObjectId
from reposcout.database import (
    get_database, get_collection, check_connection, close_connection
)
from reposcout.repository_service import get_repositories

from pymongo.errors import PyMongoError
from pymongo.collection import Collection


logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

def display_menu() -> None:
    print("\n========== RepoScout ==========")
    print("1. List repositories")
    print("2. Import repository")
    print("3. Update repository")
    print("4. Delete repository")
    print("5. Open repository in browser")
    print("6. Search repositories")
    print("7. Exit")
    print("================================")

def handle_list_repositories(repositories: Collection) -> None:
    """Display all saved repositories.""" 

    try: 
        repository_list = get_repositories(repositories)
    except PyMongoError:
        logger.exception("Failed to retrieve repositories.")
        print("\nUnable to retrieve repositories. Please try again.")
        return

    if not repository_list:
        logger.info("\nYour repository library is empty.")

    print("\n========== Saved Repositories ==========")

    for index, repository in enumerate(repository_list, start=1):
        print(f"{index}. {repository['full_name']}")

    print("========================================")


def handle_import_repository(repositories: Collection) -> None:
    """Import a repository from its GitHub URL."""

    print("\nRepository import is not implemented yet.")


def handle_update_repository(repositories: Collection) -> None:
    """Update a saved repository."""

    print("\nRepository update is not implemented yet.")


def handle_delete_repository(repositories: Collection) -> None:
    """Delete a saved repository."""

    print("\nRepository deletion is not implemented yet.")


def handle_open_repository(repositories: Collection) -> None:
    """Open a saved repository in the browser."""

    print("\nOpening repositories is not implemented yet.")


def handle_search_repositories(repositories: Collection) -> None:
    """Search saved repositories."""

    print("\nRepository search is not implemented yet.")

def get_menu_choice() -> str:
    """Get and validate the user's menu selection."""

    valid_choices = {"1", "2", "3", "4", "5", "6", "7"}

    while True:
        choice = input("\nSelect an option (1-7): ").strip()

        if choice in valid_choices:
            return choice

        print("Invalid input. Please enter a number between 1 and 7.")

def main() -> None:
    try:
        check_connection()

        db = get_database()
        repositories = get_collection(db, "repositories")
        logger.info("Connected to MongoDB Atlas.")
        logger.info("Reposcout is live.")

        while True:
            display_menu()

            choice = get_menu_choice()

            match choice:
                case "1":
                    handle_list_repositories(repositories)

                case "2":
                    handle_import_repository(repositories)

                case "3":
                    handle_update_repository(repositories)

                case "4":
                    handle_delete_repository(repositories)

                case "5":
                    handle_open_repository(repositories)

                case "6":
                    handle_search_repositories(repositories)

                case "7":
                    print("\nThank you for using RepoScout. Goodbye!")
                    break

                case _:
                    print("\nInvalid option. Please select a number from 1 to 7.")


    except PyMongoError:
        logger.exception("A database error occurred.")

    except (EOFError, KeyboardInterrupt):
        print("\n\nApplication interrupted. Exiting RepoScout.")

    finally:
        close_connection()
        logger.info("RepoScout application closed.")
    

if __name__ == "__main__":
    main()