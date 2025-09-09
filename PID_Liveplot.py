import numpy as np
import matplotlib.pyplot as plt
import threading
import queue

plt.ion()
plt.style.use('dark_background')

# ______________________________________
# PARAMETER DEFINITIONS AND DESCRIPTIONS

parameter_description = [
    ("K",   "1.   gain (K): operates outside of PID controller, acts as a multiplier for signal."),
    ("tau", "2.   Time Constant (tau): decreasing tau decreases response time (responds faster)."),
    ("Kp",  "3.   PID Proportional Gain (Kp): determines the strength of the reaction to immediate errors."),
    ("Ki",  "4.   PID Integral Gain (Ki): corrects the errors accumulated over time; eliminating steady-state errors."),
    ("Kd",  "5.   PID Derivative Gain (Kd): Reduces overshoot based upon the rate of change of errors.")
]
parameters = {
    "K": 1.0,
    "tau": 100.0,
    "Kp": 5.0,
    "Ki": 0.1,
    "Kd": 10.0
}
# ___________________________________________________________________________________________________
# input thread: to run simultaneously to simulation, allowing live updates to the plot via user input

input_queue = queue.Queue()

def input_thread():
    while True:
        print("\n Input changed parameters separated by spaces:")
        for name, desc in parameter_description:
            print(f"  {desc}")

        inp = input("\n Example : 1 2 3 4 5 \nEnter parameters or type 'q' to quit: ")
        if inp.lower() == 'q':
            input_queue.put('q')
            break
        try:
            vals = list(map(float, inp.strip().split()))
            if len(vals) == 5:
                input_queue.put(vals)
            else:
                print("User failed to input 5 values separated by spaces. Try again.")
        except Exception as e:
            print(f"Invalid input: {e}")

threading.Thread(target=input_thread, daemon=True).start()

# _____________________________
# simulation initial parameters

dt = 0.1              # timestep in seconds
total_time = 0.0      # Tracks total simulated time

y = 0.0               # output
integral = 0.0        # Integral term in PID
prev_error = 0.0      # Previous error (for derivative)
setpoint = 1.0        # Desired output (target)

# plotting data
time_data = []
output_data = []

# __________
# plot setup 

fig, ax = plt.subplots()
fig.patch.set_facecolor('#2e2e2e')
ax.set_facecolor('#2e2e2e')

line, = ax.plot([], [], color='white')  # Empty line to be updated

ax.set_xlabel("Time (s)", color='white')
ax.set_ylabel("Output", color='white')
ax.set_title("PID-Controlled System with Dark Mode", color='white')
ax.grid(True, color='#555555')  # Light grid lines
ax.set_xlim(0, 10)

# to centre the line so that it doesnt go crazy on y axis
y_range = 2.0
y_min_limit = -y_range / 2
y_max_limit = y_range / 2
ax.set_ylim(y_min_limit, y_max_limit)

# ____________________________________
# main code for running the simulation

while True:
    
    # this is for checking whether the user has input new parameters
    while not input_queue.empty():
        cmd = input_queue.get()
        if cmd == 'q':
            print("Ending simulation...")
            exit()
        else:
            for i, (key, _) in enumerate(parameter_description):
                parameters[key] = cmd[i]
            print(f"\nUpdated parameters:")
            for key, desc in parameter_description:
                print(f"  {desc}: {parameters[key]}")

    # _____________________________________
    # simple PID controller parameter calcs
   
    error = setpoint - y
    integral += error * dt
    derivative = (error - prev_error) / dt
    prev_error = error

    u = (parameters["Kp"] * error) + (parameters["Ki"] * integral) + (parameters["Kd"] * derivative)

    # _____________________________________________________________________________________________
    # EQUATION FOR SIMULATION: first order linear differential equation ----- TEST: CHANGE EQUATION
   
    dy = (-y + parameters["K"] * u) / parameters["tau"]
    y += dy * dt

    # _________________________
    # storing data for plot 

    total_time += dt
    time_data.append(total_time)
    output_data.append(y)

    # ______________________________
    # continuous live plot updating:

    ax.set_xlim(0, max(10, total_time))     # sets initial x axis limit and infinitely increases x axis as time goes on
    line.set_data(time_data, output_data)   # inputs data for line on plot ( x and y data input)

    # this is a test to adjust the location of the line on the y axis for viewing pleasure

    padding = 0.1 * y_range
    upper_limit = y_max_limit - padding
    lower_limit = y_min_limit + padding
    current_y = output_data[-1]

    if current_y > upper_limit:
        y_min_limit = current_y - y_range / 2
        y_max_limit = current_y + y_range / 2
    elif current_y < lower_limit:
        y_min_limit = current_y - y_range / 2
        y_max_limit = current_y + y_range / 2

    ax.set_ylim(y_min_limit, y_max_limit)

    plt.draw()
    plt.pause(0.05)
