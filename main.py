"""CPU Scheduling Visualizer (FCFS and SJF) - run with:  python main.py"""
import sys

try:
    from app import App
except ImportError:
    sys.exit("Tkinter is not installed")

if __name__ == "__main__":
    App().mainloop()
