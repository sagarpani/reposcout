import logging
from bson import ObjectId

from pymongo.collection import Collection
from pymongo.errors import PyMongoError

logger = logging.getLogger(__name__)

def get_repositories(repositories: Collection) -> list[dict]:
    """ Retrieve all saved repositories. """
    return list(repositories.find())

def get_repository(repositories: Collection, repository_id: ObjectId) -> dict | None:
    """Retrieve a repository by its MongoDB ObjectId."""

    return repositories.find_one({"_id": repository_id})