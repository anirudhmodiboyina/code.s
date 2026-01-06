Here is the commented code. A good name for this file would be `obstacle_avoiding_line_follower.py` or simply `autonomous_robot_control.py`.

```python
from itertools import count
from time import sleep
import sys
import time
import RPi.GPIO as GPIO

# --- Global Variables & Initial Setup ---
global x # PWM duty cycle variable for motor 1 (speed)
global y # PWM duty cycle variable for motor 2 (speed)

# Clean up any previous GPIO settings to avoid errors
GPIO.cleanup()

# Get the current pin numbering mode (optional check)
mode = GPIO.getmode()

# Set the pin numbering mode to BOARD (physical pin numbers on the header)
GPIO.setmode(GPIO.BOARD)

# Disable GPIO warnings to keep the console output clean
GPIO.setwarnings(False)

# Initialize speed variables
x = 0
y = 0

# --- Pin Definitions ---
# IR Sensor Pins (Input)
LeftIR = 11
RightIR = 13
LeftIR2 = 29
RightIR2 = 31

# Motor Driver Pins (Output)
motor1 = 19  # PWM pin for Motor 1 speed
motor2 = 21  # PWM pin for Motor 2 speed
dir1 = 36    # Direction pin for Motor 1
dir2 = 37    # Direction pin for Motor 2

# --- GPIO Setup ---
# Set up IR sensors as inputs
GPIO.setup(LeftIR, GPIO.IN)
GPIO.setup(RightIR, GPIO.IN)
GPIO.setup(LeftIR2, GPIO.IN)
GPIO.setup(RightIR2, GPIO.IN)

# Set up Motor pins as outputs
GPIO.setup(motor1, GPIO.OUT)
GPIO.setup(motor2, GPIO.OUT)
GPIO.setup(dir1, GPIO.OUT)
GPIO.setup(dir2, GPIO.OUT)

# Initialize motor directions to LOW (likely stopped or default direction)
GPIO.output(dir1, GPIO.LOW)
GPIO.output(dir2, GPIO.LOW)

# --- PWM Setup ---
# Create PWM instances with a frequency of 1000 Hz
pi_pwm1 = GPIO.PWM(motor1, 1000)
pi_pwm2 = GPIO.PWM(motor2, 1000)

# Start PWM with 0% duty cycle (motors off)
pi_pwm1.start(0)
pi_pwm2.start(0)

# Timeout for ultrasonic sensor reading (in seconds)
timeout = 0.020

# Re-importing time/GPIO is redundant, but kept to match original logic structure
import time
import RPi.GPIO as GPIO
GPIO.setmode(GPIO.BOARD)
GPIO.setwarnings(False)


# --- Functions ---

def measure_distance():
    """
    Measures the distance to an obstacle using an ultrasonic sensor (HC-SR04).
    Returns the distance in centimeters.
    """
    GPIO.setmode(GPIO.BOARD)
    # Pin 16 is used for both Trigger and Echo (common in some 3-wire configs or explicit switching)
    GPIO.setup(16, GPIO.OUT) 
    
    # Ensure Trigger is Low
    GPIO.output(16, 0)
    time.sleep(0.1)
    
    # Send a 10us pulse to Trigger
    GPIO.output(16, 1)
    time.sleep(0.000001)
    GPIO.output(16, 0)
    
    # Switch Pin 16 to Input to read the Echo pulse
    GPIO.setup(16, GPIO.IN)
    
    goodread = True
    watchtime = time.time()
    starttime = time.time() 
    
    # Wait for the Echo pin to go HIGH (Start of pulse)
    while GPIO.input(16) == 0 and goodread:
        starttime = time.time()
        if (starttime - watchtime > timeout):
            goodread = False
    
    if goodread:
        watchtime = time.time()
        # Wait for Echo pin to go LOW (End of pulse)
        while GPIO.input(16) == 1 and goodread:
            endtime = time.time()
            if (endtime - watchtime > timeout):
                goodread = False
        
        if goodread:
            # Calculate pulse duration and convert to distance (Speed of sound ~34000 cm/s)
            duration = endtime - starttime
            distance = duration * 34000 / 2
            return distance
            
    return None # Return None if reading timed out

def forward():
    """
    Moves the robot forward by setting both motor directions HIGH
    and applying a 25% duty cycle to the PWM pins.
    """
    global x
    global y
    # Note: GPIO.cleanup() inside loop functions is risky as it resets all pins.
    # Usually, we only set directions here.
    GPIO.cleanup() 
    
    # Re-setup pins because cleanup() was called
    # (This is inefficient; standard practice is to setup once at start)
    motor1 = 19
    motor2 = 21
    dir1 = 36
    dir2 = 37
    GPIO.setwarnings(False)
    GPIO.setmode(GPIO.BOARD)
    GPIO.setup(motor1, GPIO.OUT)
    GPIO.setup(motor2, GPIO.OUT)
    GPIO.setup(dir1, GPIO.OUT)
    GPIO.setup(dir2, GPIO.OUT)
    
    # Set direction forward
    GPIO.output(dir1, GPIO.HIGH)
    GPIO.output(dir2, GPIO.HIGH)
    
    # Ramp up speed (logic slightly broken in loop but sets to 25 eventually)
    for i, j in zip(range(x, 6, +5), range(y, 6, +5)):
        x = x + 5
        y = y + 5
        pi_pwm1.ChangeDutyCycle(x) 
        pi_pwm2.ChangeDutyCycle(y)
        print(x, y)
        
    # Set constant speed
    pi_pwm1.ChangeDutyCycle(25) 
    pi_pwm2.ChangeDutyCycle(25)
    print(x, y)

def left():
    """
    Turns the robot left (gentle turn) by reversing one motor 
    and moving the other forward at 20% speed.
    """
    global x
    global y
    GPIO.cleanup()
    # ... (Re-setup logic same as forward) ...
    motor1 = 19
    motor2 = 21
    dir1 = 36
    dir2 = 37
    GPIO.setwarnings(False)
    GPIO.setmode(GPIO.BOARD)
    GPIO.setup(motor1, GPIO.OUT)
    GPIO.setup(motor2, GPIO.OUT)
    GPIO.setup(dir1, GPIO.OUT)
    GPIO.setup(dir2, GPIO.OUT)
    
    # Differential steering (One High, One Low)
    GPIO.output(dir1, GPIO.HIGH)
    GPIO.output(dir2, GPIO.LOW)
    
    for i, j in zip(range(x, 6, +5), range(y, 6, +5)):
        x = x + 5
        y = y + 5
        pi_pwm1.ChangeDutyCycle(x) 
        pi_pwm2.ChangeDutyCycle(y)
        print(x, y)
        
    pi_pwm1.ChangeDutyCycle(20) 
    pi_pwm2.ChangeDutyCycle(20)
    print(x, y)

def left2():
    """
    Sharp left turn. Stops one motor (0%) and drives the other (25%).
    """
    global x
    global y
    GPIO.cleanup()
    # ... (Re-setup logic) ...
    motor1 = 19
    motor2 = 21
    dir1 = 36
    dir2 = 37
    GPIO.setwarnings(False)
    GPIO.setmode(GPIO.BOARD)
    GPIO.setup(motor1, GPIO.OUT)
    GPIO.setup(motor2, GPIO.OUT)
    GPIO.setup(dir1, GPIO.OUT)
    GPIO.setup(dir2, GPIO.OUT)
    
    GPIO.output(dir1, GPIO.HIGH)
    GPIO.output(dir2, GPIO.LOW)
    
    for i, j in zip(range(x, 6, +5), range(y, 6, +5)):
        x = x + 5
        y = y + 5
        pi_pwm1.ChangeDutyCycle(x) 
        pi_pwm2.ChangeDutyCycle(y)
        print(x, y)
        
    # Pivot turn logic
    pi_pwm1.ChangeDutyCycle(0) 
    pi_pwm2.ChangeDutyCycle(25)
    print(x, y)

def right():
    """
    Turns the robot right (gentle turn).
    """
    global x
    global y
    GPIO.cleanup()
    # ... (Re-setup logic) ...
    motor1 = 19
    motor2 = 21
    dir1 = 36
    dir2 = 37
    GPIO.setwarnings(False)
    GPIO.setmode(GPIO.BOARD)
    GPIO.setup(motor1, GPIO.OUT)
    GPIO.setup(motor2, GPIO.OUT)
    GPIO.setup(dir1, GPIO.OUT)
    GPIO.setup(dir2, GPIO.OUT)
    
    # Differential steering (Opposite of left)
    GPIO.output(dir1, GPIO.LOW)
    GPIO.output(dir2, GPIO.HIGH)
    
    for i, j in zip(range(x, 6, +5), range(y, 6, +5)):
        x = x + 5
        y = y + 5
        pi_pwm1.ChangeDutyCycle(x) 
        pi_pwm2.ChangeDutyCycle(y)
        print(x, y)
        
    pi_pwm1.ChangeDutyCycle(20) 
    pi_pwm2.ChangeDutyCycle(20)
    print(x, y)

def right2():
    """
    Sharp right turn. Drives one motor (25%) and stops the other (0%).
    """
    global x
    global y
    GPIO.cleanup()
    # ... (Re-setup logic) ...
    motor1 = 19
    motor2 = 21
    dir1 = 36
    dir2 = 37
    GPIO.setwarnings(False)
    GPIO.setmode(GPIO.BOARD)
    GPIO.setup(motor1, GPIO.OUT)
    GPIO.setup(motor2, GPIO.OUT)
    GPIO.setup(dir1, GPIO.OUT)
    GPIO.setup(dir2, GPIO.OUT)
    
    GPIO.output(dir1, GPIO.LOW)
    GPIO.output(dir2, GPIO.HIGH)

    for i, j in zip(range(x, 6, +5), range(y, 6, +5)):
        x = x + 5
        y = y + 5
        pi_pwm1.ChangeDutyCycle(x) 
        pi_pwm2.ChangeDutyCycle(y)
        print(x, y)
        
    pi_pwm1.ChangeDutyCycle(25) 
    pi_pwm2.ChangeDutyCycle(0)
    print(x, y)

def stop():
    """
    Stops the robot by reducing PWM duty cycle to 0.
    """
    global x
    global y
    # Decrease speed gradually
    for i, j in zip(range(x, 12, 1), range(y, 12, 1)):
        x = x - 5
        y = y - 5
        # Clamp values to valid PWM range 0-100
        if x > 100: x = 100
        elif x < 0: x = 0
        if y > 100: y = 100
        elif y < 0: y = 0
        
        pi_pwm1.ChangeDutyCycle(x) 
        pi_pwm2.ChangeDutyCycle(y)
        print(x, y)
        
    # Hard stop
    pi_pwm1.ChangeDutyCycle(0)
    pi_pwm2.ChangeDutyCycle(0) 
    print(x, y)

# --- Main Control Loop ---

a = 30 # Safe distance threshold in cm

while True:
    # 1. Check distance to obstacle
    distance = measure_distance()
    print("distance = ", distance, " cm")
    
    # 2. If path is clear (Distance > 30cm)
    if distance > a:
        # Re-initialize pins (necessary due to GPIO.cleanup() calls in movement functions)
        GPIO.setup(LeftIR, GPIO.IN)
        GPIO.setup(RightIR, GPIO.IN)
        GPIO.setup(LeftIR2, GPIO.IN)
        GPIO.setup(RightIR2, GPIO.IN)
        GPIO.setup(motor1, GPIO.OUT)
        GPIO.setup(motor2, GPIO.OUT)
        GPIO.setup(dir1, GPIO.OUT)
        GPIO.setup(dir2, GPIO.OUT)
        
        # 3. Read IR Sensors and Decide Movement
        # Logic: High (True) usually means black line/no reflection, Low (False) means white surface/reflection
        
        # Center sensors ON line, Outer sensors OFF -> Move Forward
        if (GPIO.input(LeftIR) == True and GPIO.input(RightIR) == True and 
            GPIO.input(LeftIR2) == False and GPIO.input(RightIR2) == False):
            forward()
            
        # Left sensor ON line, Right OFF -> Slight Left
        elif (GPIO.input(LeftIR) == True and GPIO.input(RightIR) == False and 
              GPIO.input(LeftIR2) == False and GPIO.input(RightIR2) == False):
            left()
            
        # Right sensor ON line, Left OFF -> Slight Right
        elif (GPIO.input(LeftIR) == False and GPIO.input(RightIR) == True and 
              GPIO.input(LeftIR2) == False and GPIO.input(RightIR2) == False):
            right()
            
        # Outer Right sensor detects line -> Sharp Right Turn
        elif (GPIO.input(LeftIR) == False and GPIO.input(RightIR) == False and 
              GPIO.input(LeftIR2) == False and GPIO.input(RightIR2) == True):
            right2()
            
        # Combo: Center Left & Outer Right -> Sharp Right (Priority to outer)
        elif (GPIO.input(LeftIR) == True and GPIO.input(RightIR) == True and 
              GPIO.input(LeftIR2) == False and GPIO.input(RightIR2) == True):
            right2()
            
        # Combo: Left & Outer Right -> Sharp Right
        elif (GPIO.input(LeftIR) == True and GPIO.input(RightIR) == False and 
              GPIO.input(LeftIR2) == False and GPIO.input(RightIR2) == True):
            right2()
            
        # Combo: Right & Outer Right -> Sharp Right
        elif (GPIO.input(LeftIR) == False and GPIO.input(RightIR) == True and 
              GPIO.input(LeftIR2) == False and GPIO.input(RightIR2) == True):
            right2()
            
        # Outer Left sensor detects line -> Sharp Left Turn
        elif (GPIO.input(LeftIR) == False and GPIO.input(RightIR) == False and 
              GPIO.input(LeftIR2) == True and GPIO.input(RightIR2) == False):
            left2()
            
        # Combo: Center & Outer Left -> Sharp Left
        elif (GPIO.input(LeftIR) == True and GPIO.input(RightIR) == True and 
              GPIO.input(LeftIR2) == True and GPIO.input(RightIR2) == False):
            left2()
            
        # Combo: Left & Outer Left -> Sharp Left
        elif (GPIO.input(LeftIR) == True and GPIO.input(RightIR) == False and 
              GPIO.input(LeftIR2) == True and GPIO.input(RightIR2) == False):
            left2()
            
        # Combo: Right & Outer Left -> Sharp Left
        elif (GPIO.input(LeftIR) == False and GPIO.input(RightIR) == True and 
              GPIO.input(LeftIR2) == True and GPIO.input(RightIR2) == False):
            left2()
            
        # No sensors detect line (all white/open) -> Stop
        elif (GPIO.input(LeftIR) == False and GPIO.input(RightIR) == False and 
              GPIO.input(LeftIR2) == False and GPIO.input(RightIR2) == False):
            stop()
            
        # Default case -> Stop
        else:
            stop()
            
    # 4. If Obstacle Detected (Distance < 30cm) -> Stop
    elif distance < a:
        stop()

```
