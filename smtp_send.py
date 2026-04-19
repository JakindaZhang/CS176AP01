#!/usr/bin/env python3

# Include needed libraries. Do _not_ include any libraries not included with
# Python3 (i.e. do not use `pip`).
import socket
import sys

BUFFER_SIZE = 4096

# Parse command-line arguments.
host    = sys.argv[1]
port    = int(sys.argv[2])
from_addr = sys.argv[3]
to_addr   = sys.argv[4]
subject   = sys.argv[5]

# Read the email body from standard input.
body = sys.stdin.read()

# Establish a TCP connection with the SMTP server.
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect((host, port))

# Read greeting from the server.
data = s.recv(BUFFER_SIZE)
response = data.decode('utf-8')

if not response.startswith('220'):
    raise Exception('220 reply not received from server.')

# Note: the SMTP spec requires every command to end with \r\n, not just \n.
# This applies to commands (HELO, MAIL FROM, etc.) and to the message headers
# and body sent after DATA.

# Send HELO command and get server response.
s.send('HELO client\r\n'.encode())
response = s.recv(BUFFER_SIZE).decode('utf-8')
if not response.startswith('250'):
    raise Exception('250 reply not received from server.')

# Send MAIL FROM command.
s.sendall(f'MAIL FROM: <{from_addr}>\r\n'.encode('utf-8'))
response = s.recv(BUFFER_SIZE).decode('utf-8')
if not response.startswith('250'):
    raise Exception('250 reply not received from MAIL FROM.')

# Send RCPT TO command.
s.sendall(f'RCPT TO: <{to_addr}>\r\n'.encode('utf-8'))
response = s.recv(BUFFER_SIZE).decode('utf-8')
if not response.startswith('250'):
    raise Exception('250 reply not received from RCPT TO.')

# Send DATA command.
s.sendall('DATA\r\n'.encode('utf-8'))
response = s.recv(BUFFER_SIZE).decode('utf-8')
if not response.startswith('354'):
    raise Exception('354 reply not received from DATA.')

# Send message headers and body.
normalized_body = body.replace('\r\n', '\n').replace('\r', '\n')
body_lines = normalized_body.split('\n')

stuffed_lines = []
for line in body_lines:
    if line.startswith('.'):
        stuffed_lines.append('.' + line)
    else:
        stuffed_lines.append(line)

smtp_body = '\r\n'.join(stuffed_lines)

message = (
    f'From: {from_addr}\r\n'
    f'To: {to_addr}\r\n'
    f'Subject: {subject}\r\n'
    f'\r\n'
    f'{smtp_body}\r\n'
)
s.sendall(message.encode('utf-8'))


# End message with a line containing only a period.
s.sendall(b'.\r\n')
response = s.recv(BUFFER_SIZE).decode('utf-8')
if not response.startswith('250'):
    raise Exception('250 reply not received after message body.')

# Send QUIT command.
s.sendall('QUIT\r\n'.encode('utf-8'))
response = s.recv(BUFFER_SIZE).decode('utf-8')
if not response.startswith('221'):
    raise Exception('221 reply not received from QUIT.')

# Close the socket when finished.
s.close()
