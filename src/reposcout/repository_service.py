from bson import ObjectId
import re

from pymongo.collection import Collection


def get_repositories(repositories: Collection) -> list[dict]:
    """ Retrieve all saved repositories. """
    return list(repositories.find())


def get_repository(repositories: Collection, repository_id: ObjectId) -> dict | None:
    """Retrieve a repository by its MongoDB ObjectId."""

    return repositories.find_one({"_id": repository_id})

def prepare_repository_document(repository_data: dict, note: str | None = None) -> dict:
    """Transform GitHub API data into a RepoScout document."""
    return {
        "github_id": repository_data["id"],
        "full_name": repository_data["full_name"],
        "url": repository_data["html_url"],
        "description": repository_data["description"],
        "note": note or None
    }

def add_repository(repositories: Collection, repository_document: dict) -> ObjectId:
    """Save a repository to MongoDB."""

    result = repositories.insert_one(repository_document)

    return result.inserted_id

def ensure_repository_indexes(repositories: Collection) -> None:
    """Create indexes required by the repository collection."""

    repositories.create_index(
        "github_id",
        unique=True,
        name="unique_github_id"
    )

def update_repository_note(repositories: Collection, repository_id: ObjectId, note: str | None) -> bool:
    """Update a repository's personal note."""

    result = repositories.update_one(
        {"_id": repository_id},
        {"$set": {"note": note}}
    )

    return result.matched_count == 1

def delete_repository(
    repositories: Collection,
    repository_id: ObjectId
) -> bool:
    """Delete a saved repository."""

    result = repositories.delete_one(
        {"_id": repository_id}
    )

    return result.deleted_count == 1


def search_repositories(repositories: Collection, query: str) -> list[dict]:
    """Search repositories by name, description, or personal note."""

    pattern = re.escape(query.strip())

    return list(repositories.find({
        "$or": [
            {"full_name": {"$regex": pattern, "$options": "i"}},
            {"description": {"$regex": pattern, "$options": "i"}},
            {"note": {"$regex": pattern, "$options": "i"}}
        ]
    }))