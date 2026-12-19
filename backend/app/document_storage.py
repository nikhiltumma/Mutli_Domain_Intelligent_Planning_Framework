from .core.config import PROJECT_ROOT, settings

# Directory for uploaded goal documents
DOCUMENT_STORAGE_DIR = (
    PROJECT_ROOT / "backend" / "storage" / "goal_documents"
)

# Create directory if it doesn't exist
DOCUMENT_STORAGE_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

# Upload restrictions
MAX_FILE_SIZE = settings.max_file_size

ALLOWED_EXTENSIONS = settings.allowed_extensions
