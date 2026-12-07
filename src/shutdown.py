import sys


async def shutdown_socket(
    socket,
    encryption,
    message_tag,
    message_color,
    quit_message,
    client_map=None,
    username=None,
):
    try:
        if client_map and not username:
            for values in client_map.values():
                encryption_ = values["encryption"]
                quit_encrypted = encryption_.encrypt(
                    message_tag + message_color + quit_message
                )

                writer = values["writer"]

                message_length = len(quit_encrypted)
                header = message_length.to_bytes(4, byteorder="big")
                writer.write(header + quit_encrypted)
                await writer.drain()

                writer.close()
                await writer.wait_closed()

            socket.close()
            await socket.wait_closed()
            return
        else:
            if username and client_map and not encryption:
                for client, values in client_map.items():
                    if username == values["username"]:
                        encryption = values["encryption"]
                        break

            quit_encrypted = encryption.encrypt(
                message_tag + message_color + quit_message
            )
            message_length = len(quit_encrypted)
            header = message_length.to_bytes(4, byteorder="big")

            socket.write(header + quit_encrypted)
            await socket.drain()

            socket.close()
            await socket.wait_closed()
            return
    except (OSError, RuntimeWarning, RuntimeError, ConnectionResetError) as e:
        print(e)
