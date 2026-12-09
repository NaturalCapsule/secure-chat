from shutdown import shutdown_socket

roles = {"user": 0, "staff": 1, "admin": 2, "server": 3}


def compare_roles(commander_role: str, user_role: str):
    if roles.get(commander_role) > roles.get(user_role):
        return True
    else:
        return False


def get_user_role(username, client_map):
    for client, values in client_map.items():
        if username == values["username"]:
            return values["role"]
    return False


def get_user_encryption_key(user_client, client_map):
    for client, values in client_map.items():
        if user_client == client:
            return values["encryption"]
    return False


def get_user_writer(username, client_map):
    for values in client_map.values():
        if username == values["username"]:
            return values["writer"]
    return False


def get_user_client(username, client_map):
    for client, values in client_map.items():
        if username == values["username"]:
            return client
    return False


# def send_commands_to_user(username, message, client_map, send_message_to_client):
#     user_role = get_user_role(username, client_map)
#     user_client = get_user_client(username, client_map)
#     user_writer = get_user_writer(username, client_map)
#     user_key = get_user_encryption_key(user_client, client_map)
#
#     if user_role and user_role > 0:
#         send_message_to_client("ALERT_USER|", "#ffffff", message, user_writer, user_key)
#     elif user_role == 0:
#         send_message_to_client(
#             "ALERT_USER|",
#             "#ffffff",
#             "Not available for user role.",
#             user_writer,
#             user_key,
#         )
#     else:
#         print("An error occured.")


async def kick_user(
    commander_role,
    username,
    client_map,
    share_message,
    encryption,
    logger,
    send_message_to_client,
):
    user_role = get_user_role(username, client_map)
    user_client = get_user_client(username, client_map)
    user_writer = get_user_writer(username, client_map)
    user_key = get_user_encryption_key(user_client, client_map)

    if user_role and compare_roles(commander_role, user_role) and user_client:
        await shutdown_socket(
            user_writer,
            user_key,
            "SOCKET_CLOSING|",
            "#ffffff",
            "You have been kicked.",
            client_map,
            username,
        )

        client_map.pop(user_client, None)

        message_tag = "USERS_CONNECTED|"

        userss = ""
        for user in client_map.values():
            userss += f"{user['color']}● {user['username']} ({user['role']})|USERS_LIST"

        await share_message(
            message_tag,
            "",
            userss,
            None,
            client_map,
        )

        clients_connected = str(len(client_map))
        await share_message(
            "USER_COUNT|",
            "",
            clients_connected,
            None,
            client_map,
        )
        await share_message(
            "SOCKET_CLOSING|",
            "#ffffff",
            f"{username} has been kicked",
            None,
            client_map,
        )
        logger.info(f"{username} has been kicked.")


def check_passed_time(username, client_map, current_time, backup):
    user_client = get_user_client(username, client_map)

    if client_map[user_client]["muted_until"] < current_time:
        client_map[user_client]["muted_until"] = False
        return True
    else:
        return False


async def mute(
    commander_role,
    client_map,
    commander_username,
    user_username,
    duration,
    current_time,
    share_messages,
    backup,
    logger,
):
    muted_time = current_time + duration

    user_client = get_user_client(user_username, client_map)
    user_role = get_user_role(user_username, client_map)

    if user_role and compare_roles(commander_role, user_role):
        if user_client:
            client_map[user_client]["muted_until"] = muted_time
            backup[user_username] = muted_time
            await share_messages(
                "USER_MUTED|",
                "#ffffff",
                f"{user_username} has been muted by {commander_username} for {duration} seconds.",
                None,
                client_map,
                True,
            )

            logger.info(
                f"{user_username} has been muted by {commander_username} for {duration} seconds."
            )

        else:
            logger.error(
                f"Error. Could'nt find user client '{user_username}'Action was done by {commander_username}"
            )
            print("Error. could'nt find user client")

    else:
        logger.error(
            f"Error. user role not found or comparing roles failed. Action was done by {commander_username}"
        )
        print("Error. user role not found or comparing roles failed.")


async def unmute(
    commander_role,
    client_map,
    commander_username,
    user_username,
    current_time,
    share_messages,
    backup,
    logger,
):
    user_role = get_user_role(user_username, client_map)

    if user_role and compare_roles(commander_role, user_role):
        user_client = get_user_client(user_username, client_map)
        if user_client:
            client_map[user_client]["muted_until"] = False
            backup[user_username] = False
            await share_messages(
                "USER_MUTED|",
                "#ffffff",
                f"{user_username} has been unmuted by {commander_username}.",
                None,
                client_map,
                True,
            )

            logger.info(f"{user_username} has been unmuted by {commander_username}.")

        else:
            print("Error. could'nt find users client")
            logger.error(
                f"Error. could'nt find users client.\nAction was done by {commander_username}"
            )
    else:
        logger.error(
            f"Error. user role not found or comparing roles failed.\nAction was done by {commander_username}"
        )
        print("Error. user role not found or comparing roles failed.")


def promote(
    commander_role,
    client_map,
    commander_username,
    user_username,
    database,
    promote=True,
    logger=None,
):
    user_role = get_user_role(user_username, client_map)

    if user_role and compare_roles(commander_role, user_role):
        user_role_index = roles.get(user_role)

        list_roles = list(roles.items())

        if promote:
            msg = "Promoted"
            if user_role_index == 2:
                print(
                    f"{user_username} is already an admin.\nIf you are trying to make it the 'server' you can't, since the server is the only one with the 'server' role.\nThis action was done by {commander_username}"
                )
                if logger:
                    logger.warning(
                        f"{user_username} is already an admin. This action was done by {commander_username}"
                    )

                return

            changed_role_name = list_roles[user_role_index + 1][0]

        else:
            msg = "Demoted"
            if user_role_index == 0:
                print(f"{user_username} is already at user role level.")
                if logger:
                    logger.warning(
                        f"{user_username} is already at user role level. Action done by {commander_username}"
                    )
                return
            changed_role_name = list_roles[user_role_index - 1][0]

        message = f"{msg} {user_username} to {changed_role_name} with the help of {commander_username}"

        if logger:
            logger.info(message)

        for client, values in client_map.items():
            if user_username == values["username"]:
                client_map[client]["role"] = changed_role_name
                database.update_database(changed_role_name, user_username)
                print(message)
                break
    else:
        print(
            f"An error occured.\nEither no user role found or comparing roles failed\nAction done by {commander_username}"
        )

        if logger:
            logger.error(
                f"An error occured. Either no user role found or comparing roles failed. Action done by {commander_username}. Username {user_username}"
            )


def delete_user_from_database(
    commander_role,
    client_map,
    commander_username,
    user_username,
    database,
    logger=None,
):
    database.delete_user(user_username)
    if logger:
        logger.info(
            f"Deleted {user_username} from database. Action was done by {commander_username}."
        )
