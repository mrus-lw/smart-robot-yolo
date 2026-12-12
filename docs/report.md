Smart Robot Project

🇫🇷 [Version française](rapport.md)

**Part 1: Raspberry Pi 4 (setup)**

**Introduction:**  
The goal of this part was to set up and test a Raspberry Pi 4 kit. The main objectives were to install the graphical interface and to set up ROS (Robot Operating System).

1. **Installing the graphical interface:**  

After installing Ubuntu 22.04 on the Raspberry Pi 4, a full graphical interface had to be added to make interacting with the system easier. The following commands were run to install the minimal GNOME desktop:

**Commands:**   
sudo apt update   
sudo apt upgrade \-y   
sudo apt install ubuntu-desktop \-y   
sudo reboot

Once the system had rebooted, the Ubuntu desktop was fully functional, providing a smooth graphical environment on the Raspberry Pi.

2. **Installing and configuring ROS:**   

ROS (Robot Operating System) was installed to allow robotic nodes to be developed and managed. The main steps were the following:

**Steps:**   
1\. Adding the ROS sources:   
sudo sh \-c 'echo "deb http\://packages.ros.org/ros2/ubuntu \$(lsb\_release \-sc) main" \> /etc/apt/sources.list.d/ros-latest.list' 

2\. Installing the keys:   
sudo apt install curl \-y curl \-s https\://raw.githubusercontent.com/ros/rosdistro/master/ros.asc \| sudo apt-key add \-

3\. Installing ROS Humble:   
sudo apt update sudo apt install ros-humble-desktop \-y

4\. Configuring the environment:   
echo 'source /opt/ros/humble/setup.bash' \>\> \~/.bashrc source \~/.bashrc

Once these steps were completed, ROS was fully operational on the Raspberry Pi, ready to run test nodes and packages. 

3. **Test with an interactive game**   

To check that the Raspberry Pi kit and ROS were working properly, a small interactive game was run. The game used keyboard input to move an element on the screen, showing how smoothly the board runs and how responsive the graphical interface is. 

The tests showed that the system was stable, fast and suitable for simple robotic applications. This setup will serve as a base for more advanced projects, including object detection, navigation or image processing.

**Conclusion:**   
The Raspberry Pi 4 part made it possible to set up a complete environment including a graphical interface and ROS. The hands-on tests demonstrated the reliability of the hardware and the operating system, paving the way for future robotic developments.

**Part 2: Assembling the Elegoo Smart Robot Car Kit V4 (with camera)**  
For this project, we assembled an Elegoo robot by following the video tutorial provided by the manufacturer on its website: [https\://www\.elegoo.com/blogs/arduino-projects/elegoo-smart-robot-car-kit-v4-0-tutorial](https://www.elegoo.com/blogs/arduino-projects/elegoo-smart-robot-car-kit-v4-0-tutorial)

**Part 3: Creating a virtual machine for training in Gazebo** 

We created a virtual machine in VMware, based on Ubuntu 22.04 LTS and configured with 32 GB of memory. Once the machine was up and running, we installed Gazebo using the commands below:

sudo apt update  
sudo apt upgrade \-y  
sudo apt install gazebo  
sudo apt install gazebo-common gazebo-tools gazebo-plugin-base

Once the installation was complete, we simply had to launch Gazebo with the command:   
gazebo

**Part 4: First code on the robot**

This section covers the creation of the initial code. We first explore how the robot's four motors work, then extend this code by adding the distance sensor. 

To connect our motors and sensors, we chose to use an Adeept Robot HAT board, designed specifically for the Raspberry Pi 4\. This board sits on top of the Raspberry Pi and makes it much easier to connect the robot's various motor components. However, a few adjustments and cable modifications were needed to adapt the components' connections to the HAT.

Once the wiring was done, we started by writing a test program. This code made the robot drive forward and then backward continuously, in order to check that the motors were working properly.

code link: [01\_test\_moteurs.py](../src/etapes/01_test_moteurs.py)

We then extended this code by adding the distance sensor. The goal is simple: the robot must drive forward until it detects an obstacle 15 cm away, then stop immediately.

code link: [02\_arret\_obstacle\_15cm.py](../src/etapes/02_arret_obstacle_15cm.py)

Analysing this initial code quickly helped us understand how the ultrasonic distance sensor works, which is the foundation for adding decision-making to the mobile robot.

Mounted on a servo motor, the sensor becomes a mobile "eye" that simulates spatial perception.

The decision process is as follows:

1. **Detection and Emergency Stop:** If the sensor detects an obstacle closer than 20 cm while cruising, the robot stops immediately.  
2. **Scanning the Environment:** The servo sweeps the surroundings to record the 'Left Distance' and the 'Right Distance'.  
3. **Analysis and Path Selection:** The program compares these two distances to identify the largest free area.  
4. **Executing the Manoeuvre:** The robot turns towards the direction with the most space (right or left).

After the turn, the motors are restarted so that the robot drives forward in the new, clear direction. This loop gives the robot basic autonomous navigation through obstacle avoidance.


Next, we added a small USB camera connected to the Raspberry Pi 4\. We improved the code so that when an object is detected 20 cm away by the sensor, the robot stops and takes a picture with the camera. Once our sign recognition AI is developed, this will allow us to integrate it into the code to read the signs the robot encounters.

code link: [03\_scan\_servo\_photo.py](../src/etapes/03_scan_servo_photo.py)

**Part 5: Developing the artificial intelligence for traffic sign recognition**

This section presents in detail our method for training and testing our artificial intelligence model for traffic sign recognition.

1. Model choice: 

Our object detection model is based on an existing version, specifically **YOLOv11s** (the *small* variant).

Choosing the "s" variant of YOLOv11 is a strategic decision, as it offers an **ideal trade-off between accuracy and computational efficiency**. This balance is essential for running on resource-constrained devices such as the Raspberry Pi 4\.

Despite its strong performance for a single-board computer, the Raspberry Pi 4 has limited resources. The *You Only Look Once* (YOLO) approach is known as **the fastest method for object detection**, which makes it a relevant choice for our project.

2. Dataset: 

To start training, building a dataset of traffic sign images was essential. Training a YOLO-type model generally requires between 200 and 500 images.  
   
We printed the four required signs (right, left, no entry, stop) and held an intensive photo session. We took pictures from various angles, with different backgrounds and placements, in order to expose our model to every possible variation across different environments.

3. Labelling the images with Label Studio: 

After downloading the images, each sign has to be outlined. For this task, we used Label Studio.

We start by installing Anaconda, a software distribution widely used for AI and data science, which provides the Conda tool to create and manage a stable virtual environment. This isolated environment ensures that Label Studio runs without dependency conflicts.

➡️ [https\://www\.anaconda.com/download](https://www.anaconda.com/download)

Once the installation is complete, open the **Anaconda Prompt** to create a virtual environment.

1. **Creating the virtual environment:**  
   `conda create --name yolo-env1 python=3.12`  
2. **Activating the environment:**  
   `conda activate yolo-env1`

If activation succeeds, `(yolo-env1)` will appear at the beginning of the command line.

We can now install **Label Studio**.

1. **Installing Label Studio:**  
   `pip install label-studio`  
2. **Starting Label Studio:**  
   `label-studio start`

A few moments after running this command, a page will open in your browser. Label Studio runs locally on your PC and you interact with it through this window.

**Configuring Label Studio:**

1. **Create an account** (the details don't matter, since everything stays local).  
2. On the projects page, **create a new project**.  
3. **Import the sign images** downloaded earlier.  
4. Click on **"Labeling Setup"**.  
5. Choose **"Object Detection with Bounding Boxes"**.  
6. Enter the 4 sign types as labels.  
7. **Save** the changes.

Each traffic sign then has to be outlined manually on every image, framing it as tightly as possible around its actual shape, and given the correct label.

Once all the images have been annotated, export them in **YOLO with images** format. This generates a ZIP file containing two subfolders:

* **Images**: containing the images  
* **Labels**: containing the corresponding labels

This file must be renamed **data.zip** and placed in your working folder, alongside your other files.

We can finally move on to training our model. For this, we created a Google Colab notebook. Just follow the instructions and your model will be ready to deploy.

[entrainement.ipynb](../training/)

 **Part 6: Deploying YOLO on the Raspberry Pi and integrating it into the aller.py script**

### **6.1 Goal of this step**

After training the sign detection model (best.pt file), the goal is to deploy the model on the Raspberry Pi 4 and use it in real time with a USB camera. To do this, we followed a video tutorial explaining how to install Ultralytics (YOLO) on a Raspberry Pi, then integrated the model into our main program aller.py in order to link vision (AI) to the robot's behaviour.

### **6.2 Installing Ultralytics on the Raspberry Pi**

The following commands prepare the software environment on the Raspberry Pi.

#### **1\) Updating the system**

sudo apt update && sudo apt upgrade \-y

This step avoids dependency conflicts and ensures that the system packages are up to date.

#### **2\) Creating a working folder**

mkdir yolo

cd yolo

A dedicated directory is created to isolate the project.  
**Typical working path:**

* if you are in the home directory: \~/yolo

* so the **full path** is usually: /home/pi/yolo

#### **3\) Creating a Python virtual environment**

python3 \-m venv \--system-site-packages venv

source venv/bin/activate

The virtual environment makes it possible to install Ultralytics without modifying the system Python directly.  
The \--system-site-packages option gives access to some libraries already installed on the Raspberry Pi.

#### **4\) Installing the required libraries**

pip install ultralytics

* ultralytics: runs YOLO easily (model loading, inference, export).

### **6.3 Checking the USB camera**

Before starting detection, you need to confirm that Linux recognises the camera:

ls /dev/video\*

If the camera is detected, you will typically get /dev/video0.  
 This then corresponds to the following in Python:

cap \= cv2.VideoCapture(0)

### **6.4 Downloading and testing a pre-trained YOLOv11 model**

The tutorial suggests using a lightweight **YOLOv11n** model to validate the installation.

yolo detect predict model=yolo11n.pt

This command:

* automatically downloads the yolo11n.pt weights file,

* runs a detection test,

* and confirms that YOLO is working correctly on the Raspberry Pi.

 After running it, the file appears in the working folder:  
 \~/yolo/yolo11n.pt

### **6.5 Integration into our project: linking YOLO and the robot (aller.py)**

After confirming that YOLO worked on the Raspberry Pi, we replaced the test model (yolo11n.pt) with **our model trained** on the signs, named:

MODEL\_PATH \= "/home/pi/Desktop/projet\_robo/model/my\_model.pt"

model \= YOLO(MODEL\_PATH)

### **6.6 How aller.py links vision (YOLO) to decision-making**

In our aller.py program, the main loop combines:

1. **Ultrasonic sensor**  
    The robot drives forward and reads the distance continuously:

dist\_front \= get\_distance\_cm()

If an obstacle is detected closer than DISTANCE\_STOP \= 35 cm, the robot stops and starts the camera analysis.

2. **Camera analysis \+ AI (YOLO)**  
    The detect\_sign() function:

* captures an image from the USB camera (cv2.VideoCapture(0)),

* runs YOLO on the image:

results \= model(frame, conf=CONF\_THRESHOLD, verbose=False)

* gets the detected class (right, left, no entry, stop) through CLASS\_MAPPING,

* saves an annotated image in logs\_photos/ (test evidence / logging).

3. **Robot action depending on the recognised sign**  
    Depending on the sign variable, the robot applies a rule:

* right → turn \+ drive forward

* left → turn \+ drive forward

* stop → permanent stop

* no entry or nothing detected → left/right servo scan and choice of the best side (scan\_and\_choose())

The detected sign thus becomes a **navigation instruction**.

### **6.7 Conclusion of this part**

This step allowed us to go from a model trained "on a computer" to a model actually running on an embedded platform. Ultralytics served as the basis for installing YOLO on the Raspberry Pi and validating the camera. We then integrated our my\_model.pt model into the aller.py script, allowing the robot to make decisions (turn, stop, avoid) based on sign recognition. This integration directly links perception (vision) and action (motors), which is a central element of an autonomous robot. 

# **Part 7: Testing, tuning and calibrating the robot**

### **7.1 Goal of the testing phase**

Once the whole system was integrated (motors, ultrasonic sensor, servo, camera and artificial intelligence), an in-depth testing phase was carried out to fine-tune the robot's overall behaviour.  
 The main goal of this step was to **calibrate the system's critical parameters** to ensure reliable, consistent and safe operation in real conditions.

This phase was iterative, through successive trials, directly observing the robot's behaviour after each parameter change.

### **7.2 Tuning the ultrasonic sensor (safety distance)**

The ultrasonic sensor plays a central role in the robot's safety, as it measures the distance between the robot and an obstacle by timing the return of the emitted sound wave.

In the code, the main threshold is defined by:

DISTANCE\_STOP \= 35

#### **Justification:**

* A distance that was too short caused late stops and increased the risk of collision.

* A distance that was too long caused too many stops, hurting the smoothness of movement.

After several tests, a value of **35 cm** was chosen as the best trade-off between safety, camera analysis time and continuity of movement.

### **7.3 Calibrating the ultrasonic sensor's servo**

The ultrasonic sensor is mounted on a servo motor so that it can scan the surroundings to the left and right.

The angles used are:

ANGLE\_RIGHT \= 0

ANGLE\_LEFT \= 180

ANGLE\_CENTER \= 105

Although the theoretical centre angle is 90°, the mechanical constraints of the servo mounting required an adjustment.  
 After calibration, **105°** was identified as the position actually corresponding to the sensor facing straight ahead.

This setting is essential to ensure reliable measurements when detecting obstacles in front.

### **7.4 Tuning the side distances for path selection**

During the left/right scans, the robot compares the measured distances in order to choose the clearest direction.

DISTANCE\_FREE\_SIDE \= 25

This value ensures that the chosen direction has enough space to turn and drive forward without an immediate collision.

### **7.5 Adjusting speeds and movement durations**

As the robot has no position encoders, movements are controlled using predefined speeds and durations.

Main parameters:

SPEED\_FWD \= 0.35

SPEED\_TURN \= 0.45

TIME\_TURN \= 0.5

TIME\_ESCAPE \= 1.2

* SPEED\_FWD ensures stable forward motion.

* SPEED\_TURN allows clean on-the-spot turns.

* TIME\_TURN roughly corresponds to a 90° turn.

* TIME\_ESCAPE lets the robot move away from an obstacle without immediately checking the sensor, which prevents it from getting stuck.

These parameters were adjusted gradually to obtain reproducible behaviour.

### **7.6 Tuning the YOLO model's confidence thresholds**

To limit false detections, confidence thresholds were defined:

CONF\_THRESHOLD \= 0.50

CONF\_THRESHOLD\_STOP \= 0.63

The **STOP** sign requires a higher threshold to avoid an unjustified permanent stop, while the other signs are detected with a more lenient threshold.

### **7.7 Conclusion of the testing phase**

This testing and calibration phase turned a working robot into a truly usable one.  
 The gradual adjustments took into account mechanical constraints, sensor limitations and real operating conditions.  
 The resulting robot behaves in a more stable, smoother and more reliable way.

final code link: [aller.py](../src/aller.py)

# 

# **General conclusion of the project**

This Smart Robot project made it possible to design and build an autonomous robot combining electronics, embedded programming, mobile robotics and artificial intelligence. Starting with the setup of a Raspberry Pi 4 and the installation of ROS, the project moved on to assembling a mobile robot, developing motor and sensor control code, and then integrating a visual recognition AI.

Using a YOLO model trained specifically to recognise traffic signs gave the robot genuine visual perception. Integrating this model into the aller.py script directly links computer vision to the robot's actions, by combining the ultrasonic sensor for distance measurement with the camera for interpreting the environment.

The testing and calibration phase highlighted the importance of fine-tuning parameters to ensure consistent and safe behaviour. This project therefore provides a solid foundation for future developments, such as full integration with ROS, map-based navigation, or improving the AI's real-time performance.

In conclusion, this work is a concrete example of an intelligent autonomous robot, able to perceive its environment, make decisions and act on its own.
