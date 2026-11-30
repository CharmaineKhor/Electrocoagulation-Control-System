# Electrocoagulation Control and Data Logging System

### Overview
This project was my first piece of code, originally written in 2019 to automate and control a lab-scale electrocoagulation system for my research.
The software was developed to reduce manual intervention during experiments by enabling programmable power supply control, automated electrode potential switching and real-time experimental data acquisition.
This repository retains much of the original procedural programming structure.

### Key Features
- Programmable voltage and current settings for two power supply channels.
- Graphical user interface (GUI) for experiment control.
- Real-time voltage and current data logging to Excel.
- Timestamp and elapsed experimental time recording.
- Manual and automatic electrode potential switching.
- Configurable electrode switching intervals.
- Configurable experiment duration and automatic shutdown.
- Multithreading for concurrent data acquisition and experiment control.
- Arduino-based relay control through serial communication.

### Hardware
- Siglent SPD3303X programmable DC power supply
- Arduino microcontroller
- Two-channel relay module
- Lab-scale electrocoagulation system

### System Architecture
The Python application communicates with the Siglent SPD3303X power supply through SCPI commands to configure operating parameters and acquire voltage and current measurements.
An Arduino-based hardware extension controls two relays through serial commands, enabling electrode potential switching at user-defined intervals.
Experimental measurements are recorded in an Excel workbook together with their corresponding timestamps and elapsed experimental time.

### Current Status
Hardware communication commands are currently commented out to allow basic software testing without connecting the physical instruments. Hardcoded numbers are used as simulated voltage and current measurements for data logging.
This repository represents an early-stage research automation prototype and marks the beginning of my programming journey.
