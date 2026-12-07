import asyncio

from prompt_toolkit.application import Application
from prompt_toolkit.layout.layout import Layout

from UI.keybinds import kb, key_bindings_, scroll_down_instant
from UI.layout import *
from threads import (
    get_messages,
    messages,
    count_users,
    server_uptime,
    users_connected,
    user_color,
)


show_users = [False]


async def run_app(reader, writer, encryption, username):

    ui = ui_layout(messages, count_users, server_uptime, show_users, users_connected)
    layout = Layout(ui)

    app = Application(
        layout=layout, key_bindings=kb, full_screen=True, mouse_support=True
    )

    key_bindings_(
        input_buffer,
        messages,
        encryption,
        writer,
        username,
        message_scroll,
        show_users,
        user_color,
    )

    asyncio.create_task(
        get_messages(reader, encryption, app, scroll_down_instant, message_scroll)
    )

    await app.run_async()
