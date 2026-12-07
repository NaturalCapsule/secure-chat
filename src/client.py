import asyncio

import sys

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from encryption import Encryption, serialize_public_key, serialization
import encryption


from UI.main import *

IP = None
try:
    IP = sys.argv[1].strip()
except IndexError:
    print("Enter an IP address to connect to a server")
    print("<client> <IP> <PORT>")
    sys.exit(0)
try:
    PORT = sys.argv[2].strip()
    PORT = int(PORT)
except (ValueError, IndexError):
    PORT = 6767
    print(
        f"Make sure port number is integer data type for next time.\nUsing default port {PORT}"
    )


async def main():
    try:
        reader, writer = await asyncio.open_connection(IP, PORT)

        header = await reader.readexactly(4)

        if header is None:
            print("Something went wrong when getting the server public RSA key")
            sys.exit()

        key_length = int.from_bytes(header, byteorder="big")
        public_key_bytes = await reader.readexactly(key_length)

        server_public_key = serialization.load_pem_public_key(public_key_bytes)

        key = AESGCM.generate_key(bit_length=256)
        encryption = Encryption(key)

        encrypted_aes_key = server_public_key.encrypt(
            key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )

        key_length = len(encrypted_aes_key)
        header = key_length.to_bytes(4, byteorder="big")

        writer.write(header + encrypted_aes_key)
        await writer.drain()

        print("Press '1' for login or '2' for sign up")

        choice = input("")

        if choice == "2":
            message_flag = "REGISTER|"
        elif choice == "1":
            message_flag = "LOGIN|"
        else:
            print("Invalid choice")
            writer.close()
            await writer.wait_closed()
            sys.exit()

        username = input("Enter name: ")
        password = input("Enter password: ")

        encrypted_join_message = encryption.encrypt(
            f"{message_flag}{username}\n{password}"
        )

        message_length = len(encrypted_join_message)
        header = message_length.to_bytes(4, byteorder="big")
        writer.write(header + encrypted_join_message)
        await writer.drain()

        joined_tag = "USER_JOINED|"
        encrypted_join_message = encryption.encrypt(joined_tag)

        message_length = len(encrypted_join_message)
        header = message_length.to_bytes(4, byteorder="big")
        writer.write(header + encrypted_join_message)
        await writer.drain()

        await run_app(reader, writer, encryption, username)

    except asyncio.IncompleteReadError as e:
        print("ERROR", e)


try:
    asyncio.run(main())
except ConnectionRefusedError:
    print("No connection.")
    print("Maybe you entered a wrong IP address or PORT number?")
