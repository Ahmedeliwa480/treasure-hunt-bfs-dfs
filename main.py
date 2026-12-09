"""python main.py                    -> random map
python main.py maps/2_maze.txt    -> load a map from a file"""
import sys

from gui import App

if __name__ == "__main__":
    App(sys.argv[1] if len(sys.argv) > 1 else None).loop()
