# For Siglent SPD3303X Power Supply
from tkinter import* # import everything from tkinter
from tkinter.filedialog import asksaveasfile
import os # for deleting files
import sys
from PIL import ImageTk,Image
#import pyvisa as visa # for programing instruments
import time # for sleep
from openpyxl import Workbook # for writing to excel
from openpyxl import load_workbook # for loading existing workbook
from pyfirmata import Arduino,util
import binascii
import datetime
import subprocess
import serial
import serial.tools.list_ports
import warnings
from multiprocessing import Process
import threading
from decimal import Decimal
#import sys #for opening .py file

#Automatic arduino port searching
#arduino_ports = [p.device
#    for p in serial.tools.list_ports.comports()
#    if 'Arduino' in p.description]
#if not arduino_ports:
#    raise IOError("No Arduino found")
#if len(arduino_ports) > 1:
#    warnings.warn('Multiple Arduinos found - using the first')
#arduinoData = serial.Serial(arduino_ports[0], 9600, timeout=1)

root = Tk() # the boxy window widget
root.title("Electrocoagulation System")
#rm = visa.ResourceManager()
#instadd = 'USB0::0x0483::0x7540::SPD3XIDX4R2195::INSTR'
#apple = rm.open_resource(instadd)
#apple.write_termination='\n' #automatic termination for read and write
#apple.read_termination='\n'

#apple.write('OUTP CH1,OFF')
#time.sleep(0.01)
#apple.write('OUTP CH2,OFF')
#time.sleep(0.01)

# for users to enter numbers
CH1VoltEntry = Entry(root, width=15, borderwidth = 5, font=20) # width for size, columnspan for positioning
CH1VoltEntry.grid(row=0, column=2)
CH1VoltEntry.insert(0,"0.000")#0 for box index number
  
CH1CurrEntry = Entry(root, width=15, borderwidth = 5, font=20)
CH1CurrEntry.grid(row=1, column=2)
CH1CurrEntry.insert(1,"0.000")
    
CH2VoltEntry = Entry(root, width=15, borderwidth = 5, font=20)
CH2VoltEntry.grid(row=0, column=5)
CH2VoltEntry.insert(2,"0.000")

CH2CurrEntry = Entry(root, width=15, borderwidth = 5, font=20)
CH2CurrEntry.grid(row=1, column=5)
CH2CurrEntry.insert(3,"0.000")

SwitchTimeEntry = Entry(root, width=15, borderwidth = 5, font=20)
SwitchTimeEntry.grid(row=2, column=2)
SwitchTimeEntry.insert(4,"0")
    
ABC = 1 #For switching btw CH1/CH2
check = 0 #Checking if timer should be turned on
StopSaving = 0 #To stop file saving before countdown stops
StartSaving = 1 #So file does not get saved again if FileSave is already working


#what happens after button is clicked
def SetV1():
    Func1 = Label(root, text = "           CH1 Voltage set to " + CH1VoltEntry.get() + " V           ", font=20)
    Func1.grid(row=90, column=0, columnspan=3)
#    apple.write('CH1:VOLT 0' + str(CH1VoltEntry.get()))
    time.sleep(0.01)
    CH1Volt = Decimal(CH1VoltEntry.get()).quantize(Decimal('.01'))
    
    
def SetA1():
    Func2 = Label(root, text = "           CH1 Current set to " + CH1CurrEntry.get() + " A           ", font=20)
    Func2.grid(row=91, column=0, columnspan=3)
#    apple.write('CH1:Curr 0' + str(CH1CurrEntry.get()))
    time.sleep(0.01)
    
        
def SetV2():
    Func3 = Label(root, text = "           CH2 Voltage set to " + CH2VoltEntry.get() + " V           ", font=20)
    Func3.grid(row=92, column=0, columnspan=3)
#    apple.write('CH2:VOLT 0' + str(CH2VoltEntry.get()))
    time.sleep(0.01)
    CH2Volt = Decimal(CH2VoltEntry.get()).quantize(Decimal('.01'))


def SetA2():
    Func4 = Label(root, text = "           CH2 Current set to " + CH2CurrEntry.get() + " A           ", font=20)
    Func4.grid(row=93, column=0, columnspan=3)
#    apple.write('CH2:Curr 0' + str(CH2CurrEntry.get()))
    time.sleep(0.01)


def SetAll():
    functions = [SetV1, SetV2, SetA1, SetA2, SetTime]

    for func in functions:
        threading.Thread(target=func).start() 

    
def ChannelSwitchTimer(SwitchingTime):
    global OFF
    global StopSaving

    if SwitchingTime <= 0:
        print('Not switching channels automatically')
        
    else:
        print('Switching channel every ' + str(SwitchingTime) + ' seconds')
        while StopSaving == 0:
            starttime=time.time()
            for x in range(1, SwitchingTime+1):
                Functimer = Label(root, text = str(SwitchingTime+1-x) + '    ', font=100).grid(row=93, column=5, columnspan=3)
                time.sleep(1)
                if StopSaving == 1:
                    break
            if StopSaving == 1:
                break

            endtime=time.time()
            print("Time taken = " + str(endtime-starttime) + " s")
            SWITCH()           


def Start():       
    global check    
    global StartSaving, StopSaving
    global FileName
            
    if StartSaving == 1:
        StopSaving = 0
        StartRelay = threading.Thread(target=Relay, args = (ABC,))
        StartRelay.start()
        StartSaving = 0
        wb = Workbook()
        ws = wb.active
        wb.save("Temporary.xlsx")

        Temporary = [('Microsoft Excel Worksheet', '*.trash')]
        file = asksaveasfile(filetypes = Temporary)
        if file is None:
            StartSaving = 1
            return
        FileName = str(file.name)
        print (FileName)

        wb = load_workbook('Temporary.xlsx')
        wb.save(file.name + '.xlsx')
        os.remove('Temporary.xlsx')
        file.close()
        os.remove(FileName)

#       apple.write('OUTP CH1,ON')
#       time.sleep(0.1)
#       apple.write('OUTP CH2,ON')
#       time.sleep(0.1)

        FuncOn = Label(root, text = "Instrument ON ", font=20)
        FuncOn.grid(row=3, column=2, columnspan=2)

        FileSave = threading.Thread(target=FileSaver)
        SwitchingTime = SetTime()
        Timer2 = threading.Thread(target=ChannelSwitchTimer, args=(SwitchingTime,))

        Timer2.start()
        FileSave.start()

            
#       while check == 0:
#           apple.write('SYST:STAT? 4')
#           time.sleep(1)
#           Stat = apple.read()
#           print (Stat)
#
#           if Stat != "0x4":
#               Timer2 = threading.Thread(target=ChannelSwitchTimer(SwitchingTime))
#               Timer2.start()
#               check = 1      
                
    else:
        print('Already saving CH1&2 current & voltage')
      
        FuncOn = Label(root, text = "Instrument ON ", font=20)
        FuncOn.grid(row=3, column=2, columnspan=2)
   
    #apple.write('OUTP CH1,ON')
    #time.sleep(0.1)
    #apple.write('OUTP CH2,ON')
    #time.sleep(0.1)
   
def FileSaver():
        global FileName
        global StartSaving
        global StopSaving
    
        wb = Workbook()
        ws = wb.active

        ws['A1'] = "DateTime"
        ws['B1'] = "Time from start (s)"
        ws['C1'] = "CH1 Voltage"
        ws['D1'] = "CH1 Current"
        ws['E1'] = "CH2 Voltage"
        ws['F1'] = "CH2 Current"
        wb.save(FileName + '.xlsx')
        print('reading')

        starttime = time.time()

        threading.Thread(target=OFFTimer).start()
                
        while StopSaving == 0:
            StartSaving = 0
            if StopSaving == 1:
#               apple.write('OUTP CH1,OFF')
#               time.sleep(0.01)
#               apple.write('OUTP CH2,OFF')
#               time.sleep(0.01)
                StartSaving = 1
                break
            else:
#                apple.write('MEAS:VOLT? CH1')
#                time.sleep(1)
#                Voltage1 = apple.read()
                        
#                apple.write('MEAS:CURR? CH1')
#                time.sleep(1)
#                Current1 = apple.read()
                
#                apple.write('MEAS:VOLT? CH2')
#                time.sleep(1)
#                Voltage2 = apple.read()
                        
#                apple.write('MEAS:CURR? CH2')
#                time.sleep(1)
#                Current2 = apple.read()
                
                DateTime = datetime.datetime.now()

                TimeFrom = time.time() - starttime

                Voltage1, Current1, Voltage2, Current2 = 1,2,1,2        
                ws.append([DateTime, TimeFrom, Voltage1, Current1, Voltage2, Current2]) 

                wb.save(FileName + '.xlsx')       
                time.sleep(1) 

#       apple.write('OUTP CH1,OFF')
#       time.sleep(0.01)
#       apple.write('OUTP CH2,OFF')
#       time.sleep(0.01)
        FuncOFF= Label(root, text = "Instrument OFF", font=20)
        FuncOFF.grid(row=3, column=2, columnspan=2)

        StopSaving = 1 #to break out of the loop in ChannelSwitchTimer
        StartSaving = 1

def OFFTimer():
    global StopSaving

    OFFCounter = int(OFFTime.get()) 

    for y in range (1, OFFCounter+1):
        if StopSaving == 1:
            break
        print (OFFCounter+1 - y)              
        time.sleep(1)
    
    OFF()


def OFF():
    global StopSaving, StartSaving
    
    FuncOFF= Label(root, text = "Instrument OFF", font=20)
    FuncOFF.grid(row=3, column=2, columnspan=2)

#    arduinoData.write(b'0')
    
    #print (rm.list_resources()) #important stuff
    time.sleep(0.01)
 
#    apple.write('OUTP CH1,OFF')
#    time.sleep(0.01)
#    apple.write('OUTP CH2,OFF')
#    time.sleep(0.01)

    StopSaving = 1
    StartSaving = 1

    Functimer = Label(root, text = '       ', font=100)
    Functimer.grid(row=93, column=5)
    
        
def SetTime():
    Func5 = Label(root, text = "           CH switching time set to " + SwitchTimeEntry.get() + " seconds           ", font=20)
    Func5.grid(row=94, column=0, columnspan=3)
    
    SwitchingTime = int(SwitchTimeEntry.get())
    return SwitchingTime
    
    
def SWITCH():
    global ABC    
    ABC+=1

    StartRelay = threading.Thread(target=Relay, args=(ABC,))
    StartRelay.start()


def Relay(ABC):
    
    if (ABC%2) == 0:
        FuncSwitch = Label(root, text = "Operating CH2", font=20)
        FuncSwitch.grid(row=4, column=4)
#        arduinoData.write(b'2')
        print('CH2')
    else:
        FuncSwitch = Label(root, text = "Operating CH1", font=20)
        FuncSwitch.grid(row=4, column=4)
#        arduinoData.write(b'1')
        print('CH1')
            

#default texts to be seen on widget
CH1Button1 = Button(root, text = "Set CH1 Voltage", padx=10, command=SetV1, bg="yellow", borderwidth = 3, font=20).grid(row=0, column = 1)
CH1Button2 = Button(root, text = "Set CH1 Current", padx=10  , command = SetA1, bg="yellow", borderwidth = 3, font=20).grid(row=1, column = 1)#bg=background fg=foreground
    
CH2Button1 = Button(root, text = "Set CH2 Voltage", padx=10, command=SetV2, bg="aqua", borderwidth = 3, font=20).grid(row=0, column = 4) 
CH2Button2 = Button(root, text = "Set CH2 Current", padx=10  , command=SetA2, bg="aqua", borderwidth = 3, font=20).grid(row=1, column = 4)

SetAllButton = Button(root, text = "Set All", padx=120, command=SetAll, bg="purple", fg='white', borderwidth = 3, font=20).grid(row=2, column =4, columnspan=3)
    
SwitchTimeButton = Button(root, text = "Set switching time", padx=10, command=SetTime, bg="#9999FF", borderwidth = 3, font=20).grid(row=2, column=1)
SwitchButton = Button(root, text = "SWITCH CH", padx=15, pady=15, command=SWITCH, borderwidth = 3, bg='black', fg='white', font='bold').grid(row=3, column=4)
SwitchLabel = Label(root, text = "Operating CH1", font=20).grid(row=4, column=4)
StartButton = Button(root,text = "Save file / ON", padx=28, pady=20, bg="lime", borderwidth = 5, command=Start, font=50).grid(row=3, column=0, columnspan=2)
OffButton = Button(root,text = "OFF", padx=60, pady=20, bg="#FF0099", borderwidth = 5, command=OFF, font=50).grid(row=4, column=0, columnspan=2)

OFFTimeLabel1 = Label(root, text="Auto Shut Off Time (s) ", font = 50).grid(row=0, column=0)
OFFTime = Entry(root, width=15, borderwidth = 5, font=50) # width for size, columnspan for positioning
OFFTime.grid(row=1, column=0)
OFFTime.insert(0,"10") #0 for box index number

root.mainloop()
