
from dotenv import load_dotenv
import logging

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s in %(module)s: %(message)s"
)

load_dotenv()

from src import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host='127.0.0.1', debug=True, port=5001)
