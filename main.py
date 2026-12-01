import subprocess
import sys
from pathlib import Path


def main():
    fetch_script = Path(__file__).with_name("fetch_icms.py")
    subprocess.run([sys.executable, str(fetch_script)], check=True)


if __name__ == "__main__":
    main()