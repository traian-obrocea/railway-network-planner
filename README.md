# train-travel2

Simulation of a train network and pathfinding within it

## Getting started

1. Make sure you have a working installation of Python 3.12, Docker and Docker Compose.

2. Clone this repo using the clone button. At this point, it's recommended to create a venv and activate it with:

        python -m venv venv
        source venv/bin/activate

3. In the directory where you saved the repository, run the following commands:

        pip install -r requirements.txt         # installs the required python dependencies
        docker compose up -d                    # start the database server

4. Run the following command to start the application:

        python app.py

5. You can now access the application at http://localhost:5000