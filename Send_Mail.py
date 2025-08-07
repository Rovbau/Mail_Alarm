#############################################
#
# Programm sendet E-Mail an eine Liste von Empfängern
# message =  dict{"subject": <str>, "msg": <str>}
# Verwendet die GMX SMTP-server
# POP/IMAP Zugriff auf dem Mailkonto aktivieren nötig              
#############################################

import smtplib
from time import *
from email.message import EmailMessage
from email.utils import formataddr
from getpass import getpass
import traceback

class Send_Mail():
    def __init__(self):
        self.SMTP_server = "mail.gmx.net"
        self.SMTP_port = 465
        self.sender_mail = "technischerdienst.zzm@gmx.ch"  #Passw: StrasseNr.
        print("Using default E-mail address: " + self.sender_mail)

    def sent_to_with_msg(self, password, to_address_list, message):
        if not isinstance(to_address_list, list):
            raise TypeError('Error: E-Mail Address not a <list>')
           
        for address in to_address_list:
            # Create the email
            msg = EmailMessage()
            msg["Subject"] = message["subject"]
            msg["From"] = formataddr(("Technischer Dienst", self.sender_mail))
            msg["To"] = address
            msg.set_content(message["msg"])
            # Send the email
            try:
                with smtplib.SMTP_SSL("mail.gmx.net", 465) as smtp:
                    smtp.login(self.sender_mail, password)
                    smtp.send_message(msg)
                    print(f"E-mail was sent to: {address}")
            except Exception as e:
                print("Error: Password wrong, or no Internet")
                #print(traceback.format_exc())
                raise OSError('Error: E-Mail not sent') from e
        return()

if __name__ == "__main__":
    send_mail = Send_Mail()
    password = getpass()

    mail_content ={ "subject": "Alarmmeldung", "msg": "Infotext..."}
    send_mail.sent_to_with_msg(password, ["rovbau@gmx.net"], mail_content)
