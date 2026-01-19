"""
Smart File Manager - Configuration
File type mappings and settings for the utility.
"""

# File extension to category mappings
FILE_CATEGORIES = {
    'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp', '.ico', '.tiff', '.heic'],
    'Documents': ['.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt', '.xls', '.xlsx', '.ppt', '.pptx', '.csv'],
    'Videos': ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm', '.m4v', '.mpeg'],
    'Music': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a', '.opus'],
    'Archives': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz', '.iso'],
    'Code': ['.py', '.js', '.html', '.css', '.java', '.cpp', '.c', '.h', '.cs', '.php', '.rb', '.go', '.rs', '.ts', '.json', '.xml', '.yaml', '.yml', '.sql', '.sh', '.bat', '.ps1'],
    'Executables': ['.exe', '.msi', '.app', '.dmg', '.deb', '.rpm'],
}

# Default category for unknown file types
DEFAULT_CATEGORY = 'Others'

# Backup settings
BACKUP_MANIFEST_FILE = 'backup_manifest.json'
BACKUP_DATE_FORMAT = '%Y%m%d_%H%M%S'

# Minimum file size for duplicate detection (in bytes)
DEFAULT_MIN_SIZE = 1  # 1 byte (include all files by default)

# Colors for terminal output (ANSI codes)
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def get_category(extension: str) -> str:
    """Get the category for a given file extension."""
    ext_lower = extension.lower()
    for category, extensions in FILE_CATEGORIES.items():
        if ext_lower in extensions:
            return category
    return DEFAULT_CATEGORY

def format_size(size_bytes: int) -> str:
    """Convert bytes to human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"
