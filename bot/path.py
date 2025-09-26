import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def get_env_file_path(env=None) -> str:
    if env:
        return f"{BASE_DIR}/env/.env.{env}"
    path = f"{BASE_DIR}/env/.env.{os.getenv('ENV', 'dev')}"
    if not os.path.exists(path):
        return f"{BASE_DIR}/env/.env"
    return path