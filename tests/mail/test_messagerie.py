import smtplib
import imaplib
import ssl
import socket
import getpass
import os
from email.message import EmailMessage

host = "nxl-mail-01.nexalog.test"
ip = "10.10.20.20"

# Resolution dediee au test, sans modifier le DNS systeme
original = socket.getaddrinfo

def resolve(name, *args, **kwargs):
    return original(ip if name == host else name, *args, **kwargs)

socket.getaddrinfo = resolve

context = ssl.create_default_context(
    cafile=os.path.expanduser("~/nxl-mail.crt")
)

password1 = getpass.getpass("Mot de passe mailtest1 : ")
password2 = getpass.getpass("Mot de passe mailtest2 : ")

message = EmailMessage()
message["From"] = "mailtest1@nexalog.test"
message["To"] = "mailtest2@nexalog.test"
message["Subject"] = "Validation SMTP TLS Nexalog"
message.set_content("Test de messagerie interne securisee.")

with smtplib.SMTP(host, 587, timeout=10) as smtp:
    smtp.starttls(context=context)
    smtp.login("mailtest1", password1)
    smtp.send_message(message)
    print("SMTP authentifie :", smtp.sock.version())
    print("Envoi : OK")

with imaplib.IMAP4_SSL(host, 993, ssl_context=context) as imap:
    imap.login("mailtest2", password2)
    print("IMAPS authentifie :", imap.sock.version())
    imap.select("INBOX")
    status, messages = imap.search(
        None, "SUBJECT", '"Validation SMTP TLS Nexalog"'
    )
    if status == "OK" and messages[0]:
        print("Reception : OK")
    else:
        print("Reception : message introuvable")
