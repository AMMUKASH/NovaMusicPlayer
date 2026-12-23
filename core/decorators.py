"""
Music Player, Telegram Voice Chat Bot
Copyright (c) 2021-present Asm Safone <https://github.com/AsmSafone>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU Affero General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU Affero General Public License for more details.

You should have received a copy of the GNU Affero General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>
"""

import time
from functools import wraps
from lang import load
from config import config
from datetime import datetime
from pytgcalls import PyTgCalls
from traceback import format_exc
from pyrogram import Client, enums
from typing import Union, Callable
from pyrogram.types import Message
from pytgcalls.types import Update
from core.groups import get_group, all_groups, set_default


def register(func: Callable) -> Callable:
    @wraps(func)
    async def decorator(client: Client, message: Message, *args):
        if message.chat.id not in all_groups():
            set_default(message.chat.id)
        return await func(client, message, *args)

    return decorator


def language(func: Callable) -> Callable:
    @wraps(func)
    async def decorator(client, obj: Union[Message, int, Update], *args):
        try:
            if isinstance(obj, int):
                chat_id = obj
            elif isinstance(obj, Message):
                chat_id = obj.chat.id
            elif isinstance(obj, Update):
                chat_id = obj.chat_id
            else:
                chat_id = None
            group_lang = get_group(chat_id)["lang"] if chat_id is not None else config.LANGUAGE
        except BaseException:
            group_lang = config.LANGUAGE
        lang = load(group_lang)
        return await func(client, obj, lang)

    return decorator


def only_admins(func: Callable) -> Callable:
    @wraps(func)
    async def decorator(client: Client, message: Message, *args):
        if message.from_user and (
            message.from_user.id
            in [
                admin.user.id
                async for admin in message.chat.get_members(
                    filter=enums.ChatMembersFilter.ADMINISTRATORS
                )
            ]
        ):
            return await func(client, message, *args)
        elif message.from_user and message.from_user.id in config.SUDOERS:
            return await func(client, message, *args)
        elif message.sender_chat and message.sender_chat.id == message.chat.id:
            return await func(client, message, *args)

    return decorator


def handle_error(func: Callable) -> Callable:
    @wraps(func)
    async def decorator(
        client: Union[Client, PyTgCalls], obj: Union[int, Message, Update], *args
    ):
        if isinstance(client, Client):
            pyro_client = client
        elif isinstance(client, PyTgCalls):
            pyro_client = client._app._bind_client._app
        else:
            pyro_client = None

        if isinstance(obj, int):
            chat_id = obj
        elif isinstance(obj, Message):
            chat_id = obj.chat.id
        elif isinstance(obj, Update):
            chat_id = obj.chat_id
        else:
            chat_id = None

        try:
            lang = get_group(chat_id)["lang"] if chat_id is not None else config.LANGUAGE
        except BaseException:
            lang = config.LANGUAGE

        try:
            return await func(client, obj, *args)
        except Exception:
            tb = format_exc()
            print(f"HANDLER ERROR in {func.__name__}:\n{tb}", flush=True)
            if pyro_client is None or chat_id is None:
                return
            try:
                error_msg = await pyro_client.send_message(
                    chat_id, load(lang)["errorMessage"]
                )
            except Exception:
                error_msg = None

            sudo_targets = [uid for uid in config.SUDOERS if isinstance(uid, int)]
            if sudo_targets:
                err_id = int(time.time())
                date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                link_line = (
                    f"<a href='{error_msg.link}'>Message</a>"
                    if error_msg and getattr(error_msg, "link", None)
                    else "N/A"
                )
                try:
                    await pyro_client.send_message(
                        sudo_targets[0],
                        f"-------- START CRASH LOG --------\n\n"
                        f"┌ <b>ID:</b> <code>{err_id}</code>\n"
                        f"├ <b>Chat:</b> <code>{chat_id}</code>\n"
                        f"├ <b>Date:</b> <code>{date}</code>\n"
                        f"├ <b>Link:</b> {link_line}\n"
                        f"└ <b>Traceback:</b>\n<code>{tb}</code>\n\n"
                        f"-------- END CRASH LOG --------",
                        parse_mode=enums.ParseMode.HTML,
                        disable_web_page_preview=True,
                    )
                except Exception:
                    pass

    return decorator
