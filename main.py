import os
import sys

# Change to the correct directory
os.chdir("Online examination system\\Online examination system")

# Add current directory to path for imports
sys.path.insert(0, os.getcwd())

# Execute the actual main.py
exec(open("main.py", encoding="utf-8").read())