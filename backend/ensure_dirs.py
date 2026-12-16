import os
from pathlib import Path

def ensure_directories():
    """Ensure all required directories exist"""
    base_dir = Path(__file__).resolve().parent
    
    # Create required directories
    directories = [
        base_dir / 'logs',
        base_dir / 'staticfiles',
        base_dir / 'media',
    ]
    
    for directory in directories:
        directory.mkdir(exist_ok=True)
        print(f"✅ Ensured directory exists: {directory}")
    
    # Create empty log file if it doesn't exist
    log_file = base_dir / 'logs' / 'scraper.log'
    if not log_file.exists():
        log_file.touch()
        print(f"✅ Created log file: {log_file}")

if __name__ == '__main__':
    ensure_directories()