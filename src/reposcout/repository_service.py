import logging

from pymongo.collection import Collection
from pymongo.errors import PyMongoError

logger = logging.getLogger(__name__)

def get_repositories(repositories: Collection) -> list[dict]:
    """ Retrieve all saved repositories. """
    return list(repositories.find())