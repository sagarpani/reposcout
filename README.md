# RepoScout

**A personal GitHub repository library built with Python and MongoDB.**

RepoScout is a command-line application that lets you save public GitHub repositories to your own collection. Instead of repeatedly searching through GitHub bookmarks or browser tabs, you can maintain a small, searchable library of repositories worth revisiting.

Provide a GitHub repository URL, and RepoScout fetches its metadata through the GitHub REST API before saving it to MongoDB. You can then browse your collection, attach personal notes, search saved repositories, open repositories in your browser, and remove entries when they're no longer useful.

## Screenshot

![Preview](screenshots/reposcout.png)

## Features

- **Import GitHub repositories:** Fetch public repository information directly from the GitHub REST API using a repository URL.
- **Preview before saving:** Review repository information before confirming an import.
- **Duplicate prevention:** A unique MongoDB index on the GitHub repository ID prevents duplicate entries.
- **Personal notes:** Attach your own notes to repositories to remember why you saved them.
- **Edit notes:** Update an existing note or clear it when it's no longer needed.
- **Browse your collection:** List all saved repositories and their personal notes.
- **Search repositories:** Search by repository name, description, or personal note using case-insensitive partial matching.
- **Open in browser:** Launch a saved repository directly in your default browser.
- **Delete repositories:** Remove saved entries with an explicit confirmation.
- **Error handling:** Handle invalid URLs, unavailable repositories, API rate limits, network failures, and database errors.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Application logic and CLI |
| MongoDB Atlas | Cloud database |
| PyMongo | MongoDB integration |
| Requests | GitHub REST API communication |
| urllib3 | HTTP retry and backoff strategy |
| python-dotenv | Environment variable management |
| uv | Python project and dependency management |

## Project Structure

```text
RepoScout/
│
├── screenshots/
│   └── reposcout.png
├── src/
│   └── reposcout/
│       ├── __init__.py
│       ├── main.py
│       ├── database.py
│       ├── repository_service.py
│       └── github_client.py
│
├── .env
├── .env.example
├── .gitignore
├── pyproject.toml
└── uv.lock
```

### Module Responsibilities

| Module | Responsibility |
|---|---|
| `main.py` | Application entry point, CLI menu, user interaction, and application lifecycle |
| `database.py` | MongoDB client initialization, connection checks, database access, and cleanup |
| `repository_service.py` | Repository document preparation and MongoDB CRUD/search operations |
| `github_client.py` | GitHub URL validation, API requests, retry configuration, and API exception handling |

The application separates user interaction, database operations, and external API communication to keep responsibilities clear and the code easier to maintain.

## Database Design

RepoScout uses a MongoDB database named `reposcout` with a collection named `repositories`.

Each saved repository follows a deliberately minimal document structure:

```json
{
  "_id": "MongoDB ObjectId",
  "github_id": 123456,
  "full_name": "owner/repository",
  "url": "https://github.com/owner/repository",
  "description": "Repository description",
  "note": "Personal note about this repository"
}
```

### Field Description

| Field | Description |
|---|---|
| `_id` | MongoDB-generated unique document identifier |
| `github_id` | GitHub's stable repository ID, used for duplicate prevention |
| `full_name` | Repository owner and name |
| `url` | Repository URL used to open it in a browser |
| `description` | Description retrieved from GitHub; may be `null` |
| `note` | Optional personal note maintained by the user |

The schema intentionally avoids storing unnecessary GitHub metadata. RepoScout focuses on maintaining a useful personal collection rather than duplicating information already available on GitHub.

A unique index is created on `github_id` to enforce repository uniqueness at the database level.

## Getting Started

### Prerequisites

Before running RepoScout, make sure you have:

- Python 3.10 or later
- [uv](https://docs.astral.sh/uv/)
- A [MongoDB Atlas](https://www.mongodb.com/atlas) account or another accessible MongoDB deployment
- An internet connection for GitHub API requests

### 1. Clone the repository

```bash
git clone https://github.com/sagarpani/reposcout
cd RepoScout
```

### 2. Install dependencies

```bash
uv sync
```

This creates the project environment and installs the dependencies declared in `pyproject.toml`.

### 3. Configure environment variables

Create a `.env` file in the project root.

You can use `.env.example` as a reference:

```env
MONGODB_URI=your_mongodb_connection_string
```

Replace the placeholder with your MongoDB connection string.

For MongoDB Atlas:

1. Create a cluster.
2. Create a database user with the necessary database permissions.
3. Configure network access to allow your current IP address.
4. Navigate to **Connect → Drivers**.
5. Copy the Python connection string.
6. Replace its credentials with your database user's credentials and add it to `.env`.

Keep your actual `.env` file private. Never commit database credentials or connection strings to Git.

### 4. Run the application

From the project root:

```bash
uv run python -m reposcout.main
```

## Usage

Once the application starts, you'll be presented with the main menu:

```text
========== RepoScout ==========
1. List repositories
2. Import repository
3. Edit personal note
4. Delete repository
5. Open repository in browser
6. Search repositories
7. Exit
================================

Select an option (1-7):
```

### Import a repository

Choose option `2` and provide a public GitHub repository URL.

```text
Enter GitHub repository URL:
https://github.com/tiangolo/fastapi
```

RepoScout validates the URL, fetches the repository information through the GitHub API, and asks whether you'd like to attach a personal note.

Before saving, it displays a preview and requests confirmation.

### List repositories

Choose option `1` to display your saved repositories and their personal notes.

### Edit a personal note

Choose option `3`, select a repository, and enter a new note.

Leaving the note empty clears the existing note.

### Delete a repository

Choose option `4`, select a repository, review its details, and confirm the deletion.

### Open a repository

Choose option `5` and select a repository to open its GitHub page in your default browser.

### Search repositories

Choose option `6` and enter a keyword.

RepoScout searches across:

- Repository full name
- GitHub description
- Personal note

Search is case-insensitive and supports partial matches.

## Engineering Decisions

A few implementation decisions are central to RepoScout:

**Reusable database client**

A single module-level `MongoClient` is reused throughout the application. This avoids repeatedly creating database clients and allows PyMongo to manage its connection pool.

**Separation of responsibilities**

The CLI does not directly construct database queries or handle raw HTTP responses. Database operations live in `repository_service.py`, while GitHub communication is isolated in `github_client.py`.

**HTTP retries and backoff**

The GitHub client uses a configured `requests.Session` and `HTTPAdapter` with urllib3's retry mechanism. Retries are restricted to GET requests and selected transient HTTP failures.

**Application-specific exceptions**

GitHub errors are translated into custom exceptions, allowing the CLI to handle API failures without depending on low-level Requests exceptions.

**Database-level duplicate prevention**

Repository uniqueness is enforced using a unique index on `github_id`, rather than relying only on an application-side existence check.

**Personal data stays separate**

The `note` field belongs to the user, not GitHub. It is maintained independently of the repository's GitHub metadata.

## Error Handling

RepoScout handles common failure scenarios, including:

- Invalid or unsupported GitHub URLs
- Repositories that cannot be found or accessed
- GitHub API rate limits
- Request timeouts and connection failures
- Invalid API responses
- Duplicate repository imports
- MongoDB connection and operation errors
- Invalid menu choices and repository selections

Database and HTTP resources are closed during application shutdown.

## Current Scope

RepoScout is intentionally a lightweight, single-user command-line application.

It currently focuses on importing and managing a personal collection of public GitHub repositories. It does not attempt to replace GitHub's built-in features or maintain a synchronised copy of GitHub repository metadata.

## Future Possibilities

Potential directions for future development include:

- Automated repository metadata refresh
- More advanced filtering and sorting
- A graphical or web-based interface
- User authentication and multi-user support

These are possible extensions, not features of the current implementation.

## License

No license has been specified yet. Add a license before distributing or allowing others to reuse the project.

## Author

**Sagar Sekhar Pani**

- GitHub: [@sagarpani](https://github.com/sagarpani)
- LinkedIn: [Connect with me](https://www.linkedin.com/in/sagarpani/)