# Book Tracker API

A web API for organizing books I've read, am reading, and want to read.

This is a personal project to learn backend development with Python.

## Scope

- Build a REST API in Python using `FastAPI` ([main.py](./main.py))
    - Define data model classes
    - Create endpoints for CRUD operations
    - Map endpoints to functions and implement business logic
- Verify endpoints
    - Manual testing: via `FastAPI`'s interactive GUI
    - Automated testing: via `pytest` integration tests ([test_main.py](./test_main.py))
- DevOps / DevSecOps focus
    - Containerize with Docker / Podman
        - Write instructions to build the program's environment in the [Dockerfile](./Dockerfile)
        - Build the container image with Docker / Podman
        - Run and verify the container
    - Continuous Integration (CI)
        - Write GitHub Actions workflow to automatically run unit/integration test suite and verify Docker image builds successfully on each push ([.github/workflows/ci.yml](.github/workflows/ci.yml))
    - Security automation
        - Enable Advanced Security in the GitHub repository - CodeQL code scanning, secret protection
        - Add Trivy vulnerability scanning step to CI pipeline ([.github/workflows/ci.yml](.github/workflows/ci.yml))

## Run Locally

To run the program on your own machine, download or clone the repository, then follow one of these methods:

### Using Docker (Recommended)

1. Build and run the program in a Docker container by opening the repository's root folder in a terminal and executing these commands (Note: if using Podman instead of Docker, simply swap `podman` for `docker`):

```bash
docker build -t book-tracker-api .
docker run -d -p 8000:8000 --name my-books book-tracker-api
```

2. Once the container is running,  open your web browser and go to `http://localhost:8000/docs`. You should see a control panel where you can make API calls to the program with an interactive GUI.

### Without Docker (Native)

1. Ensure you have a recent version of Python installed (e.g. Python 3.13), then create a virtual environment in the project's root folder:

```bash
cd path/to/book_tracker_api
python -m venv .venv
```

2. Activate the virtual environment:

- macOS / Linux: `source .venv/bin/activate`
- Windows (Command Prompt): `.venv\Scripts\activate`
- Windows (Git Bash): `source .venv\Scripts\activate`

(You should now see `(.venv)` at the start of your terminal line, indicating the virtual environment is active.)

3. Install the project's dependencies to your virtual environment:

```bash
pip install -r requirements.txt
```

4. Run the server and make API calls:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

Now open your web browser and go to `http://localhost:8000/docs`. You should see a control panel where you can make API calls to the program with an interactive GUI.

## Technology

- Python
- FastAPI
- pytest
- Docker / Podman