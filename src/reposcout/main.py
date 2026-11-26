import logging

from bson import ObjectId
from reposcout.database import get_database, get_collection, check_connection
from pymongo.errors import PyMongoError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def add_repository(repositories ,repository: dict) -> ObjectId | None:
    try:
        result = repositories.insert_one(repository)
        logger.info(f"Repository inserted successfully. ID: {result.inserted_id}")
        return result.inserted_id
    

    except PyMongoError:
        logger.exception(f"Could not insert repository: {repository.get("name")}")     
        return None

def main() -> None:
    try:
        check_connection()

        db = get_database()
        repositories = get_collection(db, "repositories")

    except PyMongoError:
        logger.exception("Database initialization failed.")
        return
    
    repository = {
        "name": "fastapi",
        "owner": "fastapi",
        "description": "A modern web framework for building APIs",
        "stars": 80000,
        "language": "Python",
        "tags": ["backend", "api", "python"],
        "is_favourite": False
    }

    repository_id = add_repository(repositories, repository)

    if repository_id is not None:
        print(f"Saved repository with ID: {repository_id}")


if __name__ == "__main__":
    main()


