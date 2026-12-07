import datetime
from prompt_toolkit.key_binding import KeyBindings


kb = KeyBindings()


def scroll_down_instant(message_scroll, messages):
    if message_scroll.vertical_scroll + 2 == (len(messages) * 2) - 16:
        message_scroll.vertical_scroll += 2


def key_bindings_(
    input_buffer,
    messages,
    encryption,
    writer,
    username,
    message_scroll,
    show_users,
    user_color,
):
    @kb.add("enter")
    async def send(event):
        if input_buffer.text != "" and input_buffer.text.strip():
            if input_buffer.text.strip() == "/quit":
                encrypted_data = encryption.encrypt("USER_DISCONNECTED|")

                message_length = len(encrypted_data)
                header = message_length.to_bytes(4, byteorder="big")
                writer.write(header + encrypted_data)
                await writer.drain()
                return

            elif input_buffer.text == "/list_users":
                show_users[0] = True
                input_buffer.reset()
                event.app.invalidate()
                return

            if input_buffer.text.startswith("/"):
                encrypted_data = encryption.encrypt(f"COMMAND|{input_buffer.text}")

                message_length = len(encrypted_data)
                header = message_length.to_bytes(4, byteorder="big")
                writer.write(header + encrypted_data)
                await writer.drain()

                input_buffer.reset()
                event.app.invalidate()
                return

            message_time = datetime.datetime.now()
            message_time = message_time.strftime("%I:%M %p")

            message_tag = None

            if input_buffer.text.startswith("@"):
                message_tag = "PRIVATE_CHAT|"
            else:
                message_tag = "CHAT|"

            messages.append(
                f"{user_color[0]}[{message_time}] {username} (You) > {input_buffer.text}\n"
            )
            encrypted_data = encryption.encrypt(f"{message_tag}{input_buffer.text}\n")

            message_length = len(encrypted_data)
            header = message_length.to_bytes(4, byteorder="big")

            writer.write(header + encrypted_data)
            await writer.drain()

            input_buffer.text = ""
            input_buffer.reset()

            if message_scroll.vertical_scroll + 2 == (len(messages) * 2) - 16:
                message_scroll.vertical_scroll += 2
            # messages.append("IT RAN")

    @kb.add("c-y")
    def hide_floater(event):
        show_users[0] = False
        event.app.invalidate()

    @kb.add("c-q")
    async def _(event):
        try:
            encrypted_data = encryption.encrypt("USER_DISCONNECTED|")

            message_length = len(encrypted_data)
            header = message_length.to_bytes(4, byteorder="big")
            writer.write(header + encrypted_data)
            await writer.drain()
        except BrokenPipeError as e:
            print("Error: ", e)
            print(
                "This might have happend because you exited before the app finished to close correctly."
            )

    @kb.add("up")
    def scroll_up(event):
        if message_scroll.vertical_scroll > 0:
            message_scroll.vertical_scroll -= 2
            event.app.invalidate()

    @kb.add("down")
    def scroll_down(event):
        if message_scroll.vertical_scroll < (len(messages) * 2) - 16:
            message_scroll.vertical_scroll += 2
            event.app.invalidate()
