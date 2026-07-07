import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from the workspace root or parent dirs
current_dir = Path(__file__).resolve().parent
dotenv_path = None
# Traverse up to find .env file
for parent in [current_dir] + list(current_dir.parents):
    env_file = parent / ".env"
    if env_file.exists():
        dotenv_path = env_file
        break

if dotenv_path:
    load_dotenv(dotenv_path)
else:
    load_dotenv()

class Settings:
    PROJECT_NAME: str = "Telecom Chatbot"
    
    # Path to database file
    # We want telecom.db to be in the telecom-chatbot root directory, i.e., at settings.py.parent.parent.parent.parent
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent.parent
    DB_PATH: Path = BASE_DIR / "telecom.db"
    
    @property
    def database_url(self) -> str:
        # Ensure parent directory exists
        self.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        return str(self.DB_PATH)

    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gemini-2.5-flash-lite")

settings = Settings()
