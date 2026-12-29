CPU Scheduling Simulator

An interactive CPU scheduling simulator developed using Python and Tkinter as an Operating Systems course project.

#-#-#-#-

Overview

OS Quest demonstrates how CPU scheduling algorithms work by allowing users to enter processes, visualize their execution, and compare scheduling results.

#-#-#-#-

Implemented Algorithms

- First Come First Served (FCFS)
- Non Preemptive Shortest Job First (SJF)

#-#-#-#-

Features

- Enter process IDs, arrival times, burst times, and priorities.
- Generate visual Gantt charts.
- View scheduling decisions and ready processes.
- Calculate performance metrics:
  - Completion Time (CT)
  - Turnaround Time (TAT)
  - Waiting Time (WT)
  - Throughput
  - CPU Utilization
- Step through the scheduling simulation.
- Compare FCFS and SJF results.
- Run automated algorithm tests.
#-#-#-#-

Technologies

- Python
- Tkinter
- Python standard library

#-#-#-#-

How to Run

1. Clone or download this repository.
2. Make sure Python is installed.
3. Open the project directory.
4. Run:
python main.py

#-#-#-#-

Run Tests
python -m unittest

Check the test file for the specific test cases included in the project.
#-#-#-#-

 Project Scope

This is an educational simulator, not an actual operating system scheduler. It models a single CPU and supports FCFS and non preemptive SJF scheduling.
#-#-#-#-

Future Improvements

- Add Round Robin scheduling.
- Add Priority Scheduling.
- Include response time calculations.
- Add context-switch statistics.
- Expand scheduling visualizations and testing.
#-#-#-#-

Author:
Sadeen Tariq Hussein AL Omari
