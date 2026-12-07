import sys
import asyncio

from encryption import *
from threads import *
from shutdown import shutdown_socket
from database import DataBase

try:
    PORT = sys.argv[1].strip()
    PORT = int(PORT)
except (ValueError, IndexError):
    PORT = 6767
    print(
        f"Make sure port number is integer data type for next time.\nUsing default port {PORT}"
    )


private_key = generate_private_rsa_key()
public_key_bytes = serialize_public_key(private_key)

client_list = []
messages = []

database = DataBase("database.pb", logger)

client_map = {}
users_muted = {}

up_time_ = []


async def handle_connection(reader, writer):
    try:
        key_length = len(public_key_bytes)
        header = key_length.to_bytes(4, byteorder="big")

        writer.write(header + public_key_bytes)
        await writer.drain()

        header = await reader.readexactly(4)
        key_length = int.from_bytes(header, byteorder="big")

        encrypted_aes_key = await reader.readexactly(key_length)

        aes_key = private_key.decrypt(
            encrypted_aes_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )

        encryption = Encryption(aes_key)

        await handle_client(
            reader,
            writer,
            encryption,
            up_time_,
            messages,
            client_map,
            up_time_,
            database,
            users_muted,
        )
    except asyncio.IncompleteReadError:
        print(f"Client disconnected: {writer.get_extra_info('peername')}")

    except OSError as e:
        print(f"Connection error: {writer.get_extra_info('peername')} - {e}")


async def main():
    uptime_task = asyncio.create_task(UpTime(up_time_, client_map))

    server_console_task = asyncio.create_task(
        server_console(client_map, database, users_muted)
    )
    server = await asyncio.start_server(
        lambda r, w: handle_connection(r, w), host="0.0.0.0", port=PORT
    )

    try:
        async with server:
            await server.serve_forever()

    finally:
        uptime_task.cancel()
        await asyncio.gather(uptime_task, return_exceptions=True)

        server_console_task.cancel()
        await asyncio.gather(server_console_task, return_exceptions=True)

        server.close()
        await server.wait_closed()


try:
    asyncio.run(main())
except KeyboardInterrupt:
    print("Server stopped.")
