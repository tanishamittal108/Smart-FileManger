"""
Smart File Manager - Utilities
Shared utility functions for file operations and hashing.
"""

import os
import hashlib
from typing import Generator
from config import Colors, format_size


def get_file_hash(filepath: str, block_size: int = 65536) -> str:
    """
    Calculate MD5 hash of a file.
    Uses chunked reading for memory efficiency with large files.
    """
    hasher = hashlib.md5()
    try:
        with open(filepath, 'rb') as f:
            for block in iter(lambda: f.read(block_size), b''):
                hasher.update(block)
        return hasher.hexdigest()
    except (IOError, OSError) as e:
        print(f"{Colors.FAIL}Error reading file {filepath}: {e}{Colors.ENDC}")
        return ""


def scan_directory(directory: str, recursive: bool = True) -> Generator[str, None, None]:
    """
    Scan directory and yield file paths.
    
    Args:
        directory: Path to scan
        recursive: If True, scan subdirectories as well
    
    Yields:
        Full path to each file found
    """
    if recursive:
        for root, _, files in os.walk(directory):
            for filename in files:
                yield os.path.join(root, filename)
    else:
        for item in os.listdir(directory):
            filepath = os.path.join(directory, item)
            if os.path.isfile(filepath):
                yield filepath


def ensure_directory(path: str) -> bool:
    """
    Create directory if it doesn't exist.
    
    Returns:
        True if directory exists or was created, False on error
    """
    try:
        os.makedirs(path, exist_ok=True)
        return True
    except OSError as e:
        print(f"{Colors.FAIL}Error creating directory {path}: {e}{Colors.ENDC}")
        return False


def get_unique_filepath(filepath: str) -> str:
    """
    Get a unique filepath by appending a number if file exists.
    
    Example: file.txt -> file_1.txt -> file_2.txt
    """
    if not os.path.exists(filepath):
        return filepath
    
    directory = os.path.dirname(filepath)
    filename = os.path.basename(filepath)
    name, ext = os.path.splitext(filename)
    
    counter = 1
    while True:
        new_filename = f"{name}_{counter}{ext}"
        new_filepath = os.path.join(directory, new_filename)
        if not os.path.exists(new_filepath):
            return new_filepath
        counter += 1


def print_header(text: str) -> None:
    """Print a formatted header."""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}  {text}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}\n")


def print_success(text: str) -> None:
    """Print success message in green."""
    print(f"{Colors.GREEN}✓ {text}{Colors.ENDC}")


def print_warning(text: str) -> None:
    """Print warning message in yellow."""
    print(f"{Colors.WARNING}⚠ {text}{Colors.ENDC}")


def print_error(text: str) -> None:
    """Print error message in red."""
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")


def print_info(text: str) -> None:
    """Print info message in cyan."""
    print(f"{Colors.CYAN}ℹ {text}{Colors.ENDC}")


def confirm_action(prompt: str) -> bool:
    """
    Ask user for confirmation.
    
    Returns:
        True if user confirms, False otherwise
    """
    while True:
        response = input(f"{Colors.WARNING}{prompt} (y/n): {Colors.ENDC}").strip().lower()
        if response in ['y', 'yes']:
            return True
        elif response in ['n', 'no']:
            return False
        print("Please enter 'y' or 'n'")
