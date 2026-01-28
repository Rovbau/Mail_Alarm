#############################################
#
# Programm liest Temperatur vom 1-Wire-Bus (GPIO.4 Port, Sensor ist ein DS18B20)
# Sendet E-mail wenn die Temperatur über TEMP_LIMIT ist
# Sendet E-amil wenn Temp-Sensor augefallen
# Sendet alle 30 Tage eine Mail
#
# Test_button_port  = 19
# Kontroll LED_port = 23
#
# E-mail password wird von Secret.py importiert (Sicherheit!?)
# 
# Fuer Autostart erstelle file: /etc/rc.local 
#          #!/bin/bash
#          python /home/pi/Desktop/MobilControl.py &
#############################################

from DS18B20 import *
from Send_Mail import *
from time import *
from datetime import datetime, timedelta
import Secret
from string import Template
import logging

#Use FakeGPIO if no Raspberry-Pi is available
try:    
    import RPi.GPIO as GPIO
except:  
    import FakeGPIO as GPIO
    GPIO.VERBOSE = False

GPIO.setwarnings(False)
GPIO.setmode(GPIO.BOARD)
test_button_port = 19
LED_port = 23
GPIO.setup(test_button_port, GPIO.IN, pull_up_down = GPIO.PUD_DOWN)
GPIO.setup(LED_port, GPIO.OUT)
GPIO.output(LED_port, 0)

TEMP_LIMIT = 27
TEMP_SENSOR = '/sys/bus/w1/devices/28-00000de9360c'
SEND_MAIL_TO = ["technischerdienst.zzm@gmx.ch"]  # Strasse Nr.
LOOP_TIME = 300 # Seconds
SEND_MAIL_EVERY = 1 # hours

temp_sensors = TempSensors()
send_mail = Send_Mail()
password = Secret.password
print("Reading E-mail password from Secret.py ...")

last_sent = datetime(2000, 1, 1)

logging.basicConfig(filename='mobilcontrol_logfile.log', 
                    filemode='w', 
                    format='%(levelname)s %(asctime)s %(message)s', 
                    datefmt='%m-%d-%Y %H:%M:%S',
                    level=logging.DEBUG)


mail_content ={ "subject": "Alarmmeldung...", "msg": "Infotext..."}

msg_alarm = (f"Das ist eine automatische Meldung vom ZZM \n\n"
            f"Diese Meldung wurde infolge einer Messwert Überschreitung eingeleitet. \n\n"
            f"Bitte prüfe die Angaben und leite eine Schutmassnahme ein. \n\n"
            f"Messwert : $meas_value \n\n"
            f"Danke - dein TD-ZZM Team")
msg_alarm = Template(msg_alarm)

msg_monthly_test = (f"Das ist eine automatische Meldung vom ZZM \n\n"
                        f"Diese Meldung wird jeden Monat zu Kontrollzwecken ausgelöst. \n\n"
                        f"Es ist nichts zu unternehmen. \n\n"
                        f"Messwert : $meas_value \n\n"
                        f"Gruss - dein TD-ZZM Team")
msg_monthly_test = Template(msg_monthly_test)

sleep(6) # Wait for Internet
logging.info('Start Programm MobilControl.py')

while True:
    try:
        GPIO.output(LED_port, 1)
        sleep(10)
        GPIO.output(LED_port, 0)
    
        # Read the Temperatur from Sensor
        temperatur = temp_sensors.read_temp(TEMP_SENSOR)
        temperatur = 30

        if temperatur == None:
            temperatur = -100
        else:
            print(f"The temperatur is: {temperatur} °C and the Alarm_limit is: {TEMP_LIMIT} °C.")

        # Send Mail if sensor fails
        if temperatur == -100 and (datetime.now() > (last_sent + timedelta(hours=SEND_MAIL_EVERY))):
            last_sent = datetime.now()
            print("Error reading Temp Sensor sende Mails")
            alarm_time = strftime("%d %b %Y %H:%M:%S", localtime())
            mail_content["subject"] = f"Ausfallmeldung ZZM vom {alarm_time}"
            mail_content["msg"] = msg_alarm.substitute(meas_value = "Sensor ausgefallen")
            
            send_mail.sent_to_with_msg(password, SEND_MAIL_TO, mail_content)
            logging.warning('Sent Error Mail, no Sensor found')
            continue

        # Send Mail if Temperatur limit is reached
        if (temperatur > TEMP_LIMIT) and (datetime.now() > (last_sent + timedelta(hours=SEND_MAIL_EVERY))):
            last_sent = datetime.now()
            print("Temperatur über Limit sende Mails")
            alarm_time = strftime("%d %b %Y %H:%M:%S", localtime())
            mail_content["subject"] = f"Alarmmeldung ZZM vom {alarm_time}"
            mail_content["msg"] = msg_alarm.substitute(meas_value = temperatur)

            send_mail.sent_to_with_msg(password, SEND_MAIL_TO, mail_content)
            logging.info('Sent Alarm Mail, Temperatur reached limits')

        # Send Mail every 30 days
        if (datetime.now()  > (last_sent + timedelta(days=30))) or (GPIO.input(test_button_port) == 1):
            GPIO.output(LED_port, 1)
            sleep(5)
            GPIO.output(LED_port, 0)
            last_sent = datetime.now()
            print("Sende Testmail, dann alle 30 Tage")
            alarm_time = strftime("%d %b %Y %H:%M:%S", localtime())
            mail_content["subject"] = f"Infomeldung ZZM vom {alarm_time}"
            mail_content["msg"]= msg_monthly_test.substitute(meas_value = temperatur)

            send_mail.sent_to_with_msg(password, SEND_MAIL_TO, mail_content)
            logging.info('Sent monthly Mail')

    except Exception as e:
        print(e)
        print(traceback.format_exc())
        print(f"Error sending E-mail, retry in {SEND_MAIL_EVERY} h")
        logging.warning("Error sending Mail")
    
    for i in range(100):
        sleep(LOOP_TIME / 100)
        if (GPIO.input(test_button_port) == 1):
            break
