import logging
import webbrowser

from bson import ObjectId
from reposcout.database import (
    get_database, get_collection, check_connection, close_connection
)
from reposcout.repository_service import (
    prepare_repository_document,
    add_repository,
    get_repositories,
    get_repository,
    ensure_repository_indexes,
    update_repository_note,
    delete_repository,
    search_repositories
)

from reposcout.github_client import (
    close_session,
    parse_github_url,
    fetch_repository,
    GitHubAPIError,
    GitHubNotFoundError,
    GitHubRateLimitError
)

from pymongo.errors import PyMongoError, DuplicateKeyError
from pymongo.collection import Collection


logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

def display_menu() -> None:
    print("\n========== RepoScout ==========")
    print("1. List repositories")
    print("2. Import repository")
    print("3. Edit personal note")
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
        print("\nYour repository library is empty.")
        return

    print("\n========== Saved Repositories ==========")

    for index, repository in enumerate(repository_list, start=1):
        print(f"{index}. {repository['full_name']}")
        print(f"   Note: {repository.get('note') or 'No note attached'}")

    print("========================================")

def select_repository(repository_list: list[dict]) -> ObjectId | None:
    """Allow the user to select a repository from the list."""

    print("\n========== Select Repository ==========")

    for index, repository in enumerate(repository_list, start=1):
        print(f"{index}. {repository['full_name']}")
        print(f"   Note: {repository.get('note') or 'No note attached'}")

    print("0. Go back")

    while True:
        choice = input("\nSelect a repository: ").strip()

        if choice == "0":
            return None

        if not choice.isdigit() or not (1 <= int(choice) <= len(repository_list)):
            print("Invalid selection. Please choose a valid repository number.")
            continue

        selected_repository = repository_list[int(choice) - 1]

        return selected_repository["_id"]


def handle_import_repository(repositories: Collection) -> None:
    """Import a repository from its GitHub URL."""

    url = input("\nEnter GitHub repository URL: ").strip()

    try:
        owner, repository = parse_github_url(url)
    except ValueError as error:
        print(f"\nInvalid repository URL: {error}")
        return

    print(f"\nRepository identified: {owner}/{repository}")

    try:
        repository_data = fetch_repository(owner, repository)

    except GitHubNotFoundError as error:
        print(f"\n{error}")
        return

    except GitHubRateLimitError as error:
        print(f"\n{error}")
        return

    except GitHubAPIError as error:
        logger.exception("GitHub API request failed.")
        print(f"\nUnable to fetch repository: {error}")
        return

    while True:
        add_note = input(
            "\nWould you like to attach a personal note? (y/n): "
        ).strip().lower()

        if add_note in {"y", "yes"}:
            note = input("\nEnter your note: ").strip()
            break

        if add_note in {"n", "no"}:
            note = None
            break

        print("Invalid choice. Please enter y or n.")

    repository_document = prepare_repository_document(repository_data, note)

    print("\n========== Repository Preview ==========")
    print(f"Repository:  {repository_document['full_name']}")
    print(f"URL:         {repository_document['url']}")
    print(f"Description: {repository_document['description'] or 'No description'}")
    print(f"Personal Note: {repository_document['note'] or 'No note attached'}")
    print("========================================")

    confirmation = input("\nSave this repository? (y/n): ").strip().lower()

    if confirmation not in {"y", "yes"}:
        print("\nImport cancelled.")
        return

    try:
        add_repository(repositories, repository_document)

    except DuplicateKeyError:
        print("\nThis repository is already in your library.")
        return

    except PyMongoError:
        logger.exception("Failed to save repository.")
        print("\nUnable to save repository. Please try again.")
        return

    print(f"\nSuccessfully saved {repository_document['full_name']}!")



def handle_edit_repository_note(repositories: Collection) -> None:
    """Edit the personal note attached to a repository."""

    try:
        repository_list = get_repositories(repositories)

        if not repository_list:
            print("\nYour repository library is empty.")
            return

        repository_id = select_repository(repository_list)

        if repository_id is None:
            return

        note = input("\nEnter your new note (leave empty to clear): ").strip()

        updated = update_repository_note(
            repositories,
            repository_id,
            note or None
        )

        if updated:
            print("\nPersonal note updated successfully.")
        else:
            print("\nRepository not found.")

    except PyMongoError:
        logger.exception("Failed to update repository note.")
        print("\nUnable to update the personal note. Please try again.")

def handle_delete_repository(repositories: Collection) -> None:
    """Delete a saved repository."""

    try:
        repository_list = get_repositories(repositories)

        if not repository_list:
            print("\nYour repository library is empty.")
            return

        repository_id = select_repository(repository_list)

        if repository_id is None:
            return

        repository = get_repository(repositories, repository_id)

        if repository is None:
            print("\nRepository not found.")
            return

        print("\n========== Repository Details ==========")
        print(f"Repository: {repository['full_name']}")
        print(f"Note: {repository.get('note') or 'No note attached'}")
        print("========================================")


        confirmation = input(
            "\nAre you sure you want to delete this repository? (y/n): "
        ).strip().lower()

        if confirmation not in {"y", "yes"}:
            print("\nDeletion cancelled.")
            return

        deleted = delete_repository(repositories, repository_id)

        if deleted:
            print(f"\nSuccessfully deleted {repository['full_name']}!")
        else:
            print("\nRepository could not be found.")

    except PyMongoError:
        logger.exception("Failed to delete repository.")
        print("\nUnable to delete the repository. Please try again.")


def handle_open_repository(repositories: Collection) -> None:
    """Open a saved repository in the browser."""

    try:
        repository_list = get_repositories(repositories)

        if not repository_list:
            print("\nYour repository library is empty.")
            return

        repository_id = select_repository(repository_list)

        if repository_id is None:
            return

        repository = get_repository(repositories, repository_id)

        if repository is None:
            print("\nRepository not found.")
            return

        url = repository.get("url")

        if not url:
            print("\nRepository URL is unavailable.")
            return

        if webbrowser.open(url):
            print(f"\nOpening {repository['full_name']} in your browser...")
        else:
            print("\nUnable to open the repository in your browser.")

    except PyMongoError:
        logger.exception("Failed to retrieve the selected repository.")
        print("\nUnable to retrieve repository information. Please try again.")



def handle_search_repositories(repositories: Collection) -> None:
    """Search saved repositories."""

    query = input("\nEnter a search keyword: ").strip()

    if not query:
        print("\nSearch keyword cannot be empty.")
        return

    try:
        results = search_repositories(repositories, query)

        if not results:
            print(f"\nNo repositories found matching '{query}'.")
            return

        print("\n========== Search Results ==========")

        for index, repository in enumerate(results, start=1):
            print(f"{index}. {repository['full_name']}")
            print(
                f"   Note: {repository.get('note') or 'No note attached'}"
            )

        print("====================================")

    except PyMongoError:
        logger.exception("Failed to search repositories.")
        print("\nUnable to search repositories. Please try again.")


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
        ensure_repository_indexes(repositories)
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
                    handle_edit_repository_note(repositories)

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
        try:
            close_session()
        finally:
            close_connection()

        logger.info("RepoScout application closed.")
    

if __name__ == "__main__":
    main()