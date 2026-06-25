cat > /root/auto/main.py << 'ENDOFFILE'
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import asyncio
import os
import sys
import io
import json
import time
import logging
import aiohttp
from datetime import datetime
from typing import Dict, List, Optional, Tuple

if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
if sys.stderr.encoding != 'utf-8':
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

try:
    from telethon import TelegramClient, events, functions, types
    from telethon.errors import FloodWaitError
    from colorama import init, Fore
except ImportError as e:
    print(f"Kutubxona xatosi: {e}")
    print("pip install telethon colorama aiohttp")
    sys.exit(1)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('userbot.log', encoding='utf-8'),
        logging.StreamHandler(stream=sys.stdout)
    ]
)
logger = logging.getLogger(__name__)
init(autoreset=True)

TELEGRAM_GIFTS = {
    '5170145012310081615': {'name': 'Yurakcha',       'emoji': '❤️',  'price': 15,  'type': 'unlimited'},
    '5170233102089322756': {'name': 'Ayiqcha',        'emoji': '🧸',  'price': 15,  'type': 'unlimited'},
    '5170250947678437525': {'name': "Sovg'a",         'emoji': '🎁',  'price': 25,  'type': 'unlimited'},
    '5168103777563050263': {'name': 'Atirgul',        'emoji': '🌹',  'price': 25,  'type': 'unlimited'},
    '5170144170496491616': {'name': 'Tort',           'emoji': '🎂',  'price': 50,  'type': 'unlimited'},
    '5170314324215857265': {'name': 'Guldasta',       'emoji': '💐',  'price': 50,  'type': 'unlimited'},
    '5170564780938756245': {'name': 'Raketa',         'emoji': '🚀',  'price': 50,  'type': 'unlimited'},
    '6028601630662853006': {'name': 'Shampan',        'emoji': '🍾',  'price': 50,  'type': 'unlimited'},
    '5168043875654172773': {'name': 'Yulduz',         'emoji': '⭐',  'price': 100, 'type': 'unlimited'},
    '5170690322832818290': {'name': 'Uzuk',           'emoji': '💍',  'price': 100, 'type': 'unlimited'},
    '5170521118301225164': {'name': 'Premium yulduz', 'emoji': '⭐',  'price': 100, 'type': 'unlimited'},
    '5956217000635139069': {'name': 'Unique 1',       'emoji': '⭐',  'price': 50,  'type': 'unique'},
    '5922558454332916696': {'name': 'Unique 2',       'emoji': '⭐',  'price': 50,  'type': 'unique'},
    '5800655655995968830': {'name': 'Unique 3',       'emoji': '⭐',  'price': 50,  'type': 'unique'},
    '5801108895304779062': {'name': 'Unique 4',       'emoji': '⭐',  'price': 50,  'type': 'unique'},
    '5866352046986232958': {'name': 'Unique 5',       'emoji': '⭐',  'price': 50,  'type': 'unique'},
    '5893356958802511476': {'name': 'Unique 6',       'emoji': '⭐',  'price': 50,  'type': 'unique'},
    '5935895822435615975': {'name': 'Unique Gift 7',  'emoji': '🎁',  'price': 50,  'type': 'unique'},
    '5969796561943660080': {'name': 'Unique Gift 8',  'emoji': '🎁',  'price': 50,  'type': 'unique'},
}

ACCOUNTS_FILE = 'accounts.json'
MEDIA_DIR     = 'saved_media'
os.makedirs(MEDIA_DIR, exist_ok=True)


def load_accounts() -> list:
    if os.path.exists(ACCOUNTS_FILE):
        try:
            with open(ACCOUNTS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return []


def save_accounts(accounts: list):
    with open(ACCOUNTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(accounts, f, ensure_ascii=False, indent=2)


def get_state_file(account_index: int) -> str:
    return 'state_{}.json'.format(account_index)


def load_state(account_index: int) -> dict:
    default = {
        'auto_post': {
            'active': False,
            'url': None,
            'interval': 60,
            'groups': [],
            'excluded_groups': [],
            'sent_messages': {}
        },
        'auto_text': {
            'active': False,
            'text': None,
            'media_path': None,
            'interval': 60,
            'groups': [],
            'excluded_groups': [],
            'sent_messages': {}
        },
        'online': False
    }
    fname = get_state_file(account_index)
    if os.path.exists(fname):
        try:
            with open(fname, 'r', encoding='utf-8') as f:
                data = json.load(f)
            for k, v in default.items():
                if k not in data:
                    data[k] = v
                elif isinstance(v, dict):
                    for kk, vv in v.items():
                        if kk not in data[k]:
                            data[k][kk] = vv
            return data
        except Exception:
            pass
    return default


def save_state(state: dict, account_index: int):
    with open(get_state_file(account_index), 'w', encoding='utf-8') as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def setup_accounts():
    accounts = load_accounts()

    print(Fore.CYAN + "\n" + "=" * 52)
    print(Fore.CYAN + "   AKKAUNT BOSHQARUVI")
    print(Fore.CYAN + "=" * 52)

    if accounts:
        print(Fore.GREEN + "\n Mavjud akkauntlar ({} ta):".format(len(accounts)))
        for i, acc in enumerate(accounts):
            print(Fore.YELLOW + "  [{}] API_ID: {}  |  Hash: {}...".format(i, acc['api_id'], acc['api_hash'][:8]))
    else:
        print(Fore.YELLOW + "\n Hech qanday akkaunt yo'q.")

    print(Fore.CYAN + "\nNima qilmoqchisiz?")
    print("  1) Yangi akkaunt qo'shish")
    print("  2) Akkaunt o'chirish")
    print("  3) Boshlash (barcha akkauntlar bilan)")
    print("  4) Faqat bitta akkaunt bilan boshlash")

    choice = input(Fore.WHITE + "\nTanlang (1/2/3/4): ").strip()

    if choice == '1':
        print(Fore.YELLOW + "\nhttps://my.telegram.org dan API ma'lumotlarini oling")
        try:
            api_id   = int(input("API ID  : ").strip())
            api_hash = input("API Hash: ").strip()
        except ValueError:
            print(Fore.RED + "API ID son bo'lishi kerak!")
            return setup_accounts()

        for acc in accounts:
            if acc['api_id'] == api_id:
                print(Fore.RED + "Bu API ID allaqachon mavjud!")
                return setup_accounts()

        accounts.append({'api_id': api_id, 'api_hash': api_hash})
        save_accounts(accounts)
        print(Fore.GREEN + "Akkaunt qo'shildi! Jami: {} ta".format(len(accounts)))
        return setup_accounts()

    elif choice == '2':
        if not accounts:
            print(Fore.RED + "O'chirish uchun akkaunt yo'q!")
            return setup_accounts()
        try:
            idx = int(input("O'chirish uchun raqam (0-{}): ".format(len(accounts)-1)).strip())
            removed = accounts.pop(idx)
            save_accounts(accounts)
            sf = get_state_file(idx)
            if os.path.exists(sf):
                os.remove(sf)
            print(Fore.GREEN + "Akkaunt o'chirildi: {}".format(removed['api_id']))
        except (ValueError, IndexError):
            print(Fore.RED + "Noto'g'ri raqam!")
        return setup_accounts()

    elif choice == '3':
        if not accounts:
            print(Fore.RED + "Avval akkaunt qo'shing!")
            return setup_accounts()
        return accounts, list(range(len(accounts)))

    elif choice == '4':
        if not accounts:
            print(Fore.RED + "Avval akkaunt qo'shing!")
            return setup_accounts()
        try:
            idx = int(input("Akkaunt raqami (0-{}): ".format(len(accounts)-1)).strip())
            if idx < 0 or idx >= len(accounts):
                raise ValueError
        except ValueError:
            print(Fore.RED + "Noto'g'ri raqam!")
            return setup_accounts()
        return accounts, [idx]

    else:
        print(Fore.RED + "Noto'g'ri tanlov!")
        return setup_accounts()


class AccountBot:

    def __init__(self, api_id: int, api_hash: str, account_index: int):
        self.api_id        = api_id
        self.api_hash      = api_hash
        self.index         = account_index
        self.client        = None
        self.me            = None
        self.start_time    = time.time()
        self.state         = load_state(account_index)
        self._auto_post_task = None
        self._auto_text_task = None
        self._online_task    = None
        self.session_name    = 'userbot_session_{}'.format(account_index)

    @property
    def tag(self) -> str:
        name = self.me.first_name if self.me else 'Akkaunt#{}'.format(self.index)
        return '[{}]'.format(name)

    async def is_saved(self, event) -> bool:
        peer = await event.get_chat()
        return getattr(peer, 'id', None) == self.me.id

    async def get_balance(self) -> int:
        try:
            result = await self.client(functions.payments.GetStarsStatusRequest(
                peer=await self.client.get_input_entity('me')
            ))
            if result and hasattr(result, 'balance'):
                bal = result.balance
                return bal.amount if hasattr(bal, 'amount') else int(bal)
        except Exception:
            pass
        try:
            result = await self.client(functions.payments.GetStarsBalanceRequest())
            if result and hasattr(result, 'balance'):
                return result.balance.amount if hasattr(result.balance, 'amount') else int(result.balance)
        except Exception:
            pass
        return 0

    async def send_real_gift(self, gift_id: str, user_id: int) -> Tuple[bool, str]:
        if gift_id not in TELEGRAM_GIFTS:
            return False, "Gift topilmadi"
        gift = TELEGRAM_GIFTS[gift_id]
        bal  = await self.get_balance()
        if bal < gift['price']:
            return False, "Balans yetarli emas! Kerak: {} , Sizda: {}".format(gift['price'], bal)
        try:
            peer    = await self.client.get_input_entity(user_id)
            invoice = types.InputInvoiceStarGift(hide_name=False, peer=peer, gift_id=int(gift_id))
            form    = await self.client(functions.payments.GetPaymentFormRequest(invoice=invoice))
            await self.client(functions.payments.SendStarsFormRequest(form_id=form.form_id, invoice=invoice))
            return True, "{} {} yuborildi! -{}".format(gift['emoji'], gift['name'], gift['price'])
        except FloodWaitError as e:
            return False, "Flood wait: {} s".format(e.seconds)
        except Exception as e:
            return False, str(e)

    async def get_all_groups(self) -> list:
        groups = []
        async for dialog in self.client.iter_dialogs():
            if dialog.is_group or dialog.is_channel:
                groups.append({'id': dialog.id, 'name': dialog.name})
        return groups

    async def fetch_url_text(self, url: str) -> Optional[str]:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=15)) as r:
                    return await r.text()
        except Exception as e:
            logger.error("{} URL fetch xatolik: {}".format(self.tag, e))
            return None

    async def download_media_from_message(self, message) -> Optional[str]:
        try:
            if message.media:
                path = await self.client.download_media(message.media, file=MEDIA_DIR)
                return path
        except Exception as e:
            logger.error("{} Media yuklashda xatolik: {}".format(self.tag, e))
        return None

    async def send_to_group(self, gid: int, text: Optional[str], media_path: Optional[str], entities=None) -> Optional[int]:
        try:
            if media_path and os.path.exists(media_path):
                msg = await self.client.send_message(
                    int(gid), message=text or '', file=media_path,
                    formatting_entities=entities
                )
            else:
                msg = await self.client.send_message(
                    int(gid), message=text or '', formatting_entities=entities
                )
            return msg.id
        except FloodWaitError as e:
            await asyncio.sleep(e.seconds)
            return await self.send_to_group(gid, text, media_path, entities)
        except Exception as e:
            logger.warning("{} Guruhga {} yuborishda xatolik: {}".format(self.tag, gid, e))
            return None

    async def _auto_post_loop(self):
        while self.state['auto_post']['active']:
            cfg  = self.state['auto_post']
            text = await self.fetch_url_text(cfg['url'])
            if text:
                for gid in list(cfg['groups']):
                    if str(gid) in cfg['excluded_groups'] or gid in cfg['excluded_groups']:
                        continue
                    mid = await self.send_to_group(int(gid), text, None)
                    if mid:
                        key = str(gid)
                        cfg['sent_messages'].setdefault(key, []).append(mid)
                        save_state(self.state, self.index)
                    await asyncio.sleep(1)
            await asyncio.sleep(cfg['interval'])

    async def _auto_text_loop(self):
        while self.state['auto_text']['active']:
            cfg        = self.state['auto_text']
            text       = cfg.get('text')
            media_path = cfg.get('media_path')

            tl_entities = None
            if cfg.get('entities'):
                try:
                    tl_entities = []
                    for ent in cfg['entities']:
                        if ent['type'] == 'custom_emoji':
                            tl_entities.append(types.MessageEntityCustomEmoji(
                                offset=ent['offset'], length=ent['length'],
                                document_id=ent['document_id']
                            ))
                        elif ent['type'] == 'bold':
                            tl_entities.append(types.MessageEntityBold(offset=ent['offset'], length=ent['length']))
                        elif ent['type'] == 'italic':
                            tl_entities.append(types.MessageEntityItalic(offset=ent['offset'], length=ent['length']))
                        elif ent['type'] == 'code':
                            tl_entities.append(types.MessageEntityCode(offset=ent['offset'], length=ent['length']))
                except Exception as e:
                    logger.warning("{} Entities tiklashda xatolik: {}".format(self.tag, e))

            for gid in list(cfg['groups']):
                if str(gid) in cfg['excluded_groups'] or gid in cfg['excluded_groups']:
                    continue
                mid = await self.send_to_group(int(gid), text, media_path, tl_entities)
                if mid:
                    key = str(gid)
                    cfg['sent_messages'].setdefault(key, []).append(mid)
                    save_state(self.state, self.index)
                await asyncio.sleep(1)
            await asyncio.sleep(cfg['interval'])

    async def _online_loop(self):
        while self.state['online']:
            try:
                await self.client(functions.account.UpdateStatusRequest(offline=False))
            except Exception as e:
                logger.warning("{} Online update xatolik: {}".format(self.tag, e))
            await asyncio.sleep(60)

    async def cmd_help(self, event):
        text = (
            "USERBOT KOMANDALARI v10.0  {}\n"
            "(Faqat Saved Messages da ishlaydi)\n\n"
            "AKKAUNT:\n"
            ".accounts — barcha akkauntlar\n\n"
            "GIFT:\n"
            ".gifts — giftlar royxati\n"
            ".buy [gift_id] @user — gift yuborish\n"
            ".balance — stars balansi\n\n"
            "AUTO POST:\n"
            ".setpost [url] [interval_s]\n"
            ".setgroup — guruhlar tanlash\n"
            ".excludepost [id1,id2]\n"
            ".stopauto — toxtatish\n\n"
            "AUTO TEXT:\n"
            ".settext [matn] [interval_s]\n"
            ".settextgroup — guruhlar tanlash\n"
            ".excludetext [id1,id2]\n"
            ".stopauto — toxtatish\n\n"
            "OCHIRISH:\n"
            ".deleteposts\n\n"
            "ONLINE:\n"
            ".online — 24/7 online\n"
            ".stoponline\n\n"
            "BOSHQA:\n"
            ".stats — statistika\n"
            ".stop — botni toxtatish"
        ).format(self.tag)
        await event.edit(text)

    async def cmd_accounts(self, event):
        accounts = load_accounts()
        text = "AKKAUNTLAR ({} ta)\n\n".format(len(accounts))
        for i, acc in enumerate(accounts):
            marker = ">> " if i == self.index else "   "
            text += "{} [{}] API_ID: {}\n".format(marker, i, acc['api_id'])
        text += "\nYangi akkaunt: botni qayta ishga tushirib qo'shing"
        await event.edit(text)

    async def cmd_gifts(self, event):
        bal  = await self.get_balance()
        text = "GIFTLAR | Balans: {} \n\nUNLIMITED:\n".format(bal)
        for gid, g in TELEGRAM_GIFTS.items():
            if g['type'] != 'unlimited':
                continue
            ok = "OK" if bal >= g['price'] else "X"
            text += "[{}] {} {} — {}\n{}\n\n".format(ok, g['emoji'], g['name'], g['price'], gid)
        text += "UNIQUE:\n"
        for gid, g in TELEGRAM_GIFTS.items():
            if g['type'] != 'unique':
                continue
            ok = "OK" if bal >= g['price'] else "X"
            text += "[{}] {} {} — {}\n{}\n\n".format(ok, g['emoji'], g['name'], g['price'], gid)
        text += "Yuborish: .buy [gift_id] @username"
        await event.edit(text)

    async def cmd_balance(self, event):
        bal = await self.get_balance()
        await event.edit("Stars balansi: {}\n{}".format(bal, datetime.now().strftime('%d.%m.%Y %H:%M')))

    async def cmd_buy(self, event, parts):
        if len(parts) < 3:
            await event.edit("Format: .buy [gift_id] @username")
            return
        gift_id  = parts[1]
        username = parts[2].lstrip('@')
        if gift_id not in TELEGRAM_GIFTS:
            await event.edit("Gift topilmadi! .gifts yozing")
            return
        try:
            user = await self.client.get_entity(username)
        except Exception as e:
            await event.edit("Foydalanuvchi topilmadi: {}".format(e))
            return
        await event.edit("Yuborilmoqda...")
        ok, msg = await self.send_real_gift(gift_id, user.id)
        bal = await self.get_balance()
        if ok:
            await event.edit("{}\n@{}\nQolgan balans: {}".format(msg, username, bal))
        else:
            await event.edit("Xatolik: {}".format(msg))

    async def cmd_setpost(self, event, parts):
        if len(parts) < 2:
            await event.edit("Format: .setpost [url] [interval_s]")
            return
        url      = parts[1]
        interval = int(parts[2]) if len(parts) >= 3 and parts[2].isdigit() else 60
        self.state['auto_post']['url']      = url
        self.state['auto_post']['interval'] = interval
        save_state(self.state, self.index)
        await event.edit("Post URL saqlandi\n{}\nInterval: {}s\n\nGuruhlarni tanlash: .setgroup".format(url, interval))

    async def cmd_setgroup(self, event):
        groups = await self.get_all_groups()
        if not groups:
            await event.edit("Hech qanday guruh topilmadi")
            return
        text = "GURUHLAR (Post uchun)\n\n"
        for g in groups[:50]:
            text += "- {}\n  ID: {}\n".format(g['name'], g['id'])
        self.state['auto_post']['groups'] = [str(g['id']) for g in groups]
        self.state['auto_post']['active'] = True
        save_state(self.state, self.index)
        if self._auto_post_task:
            self._auto_post_task.cancel()
        self._auto_post_task = asyncio.create_task(self._auto_post_loop())
        await event.edit(text)

    async def cmd_excludepost(self, event, parts):
        if len(parts) < 2 or parts[1] == '0':
            self.state['auto_post']['excluded_groups'] = []
            save_state(self.state, self.index)
            await event.edit("Barcha guruhlarga post yuboriladi")
            return
        ids = [x.strip() for x in ' '.join(parts[1:]).split(',')]
        self.state['auto_post']['excluded_groups'] = ids
        save_state(self.state, self.index)
        await event.edit("{} ta guruh chiqarib tashlandi".format(len(ids)))

    async def cmd_settext(self, event, raw: str):
        content = raw[len('.settext'):].strip()
        if not content:
            await event.edit("Format: .settext [matn] [interval_s]")
            return
        parts2   = content.rsplit(' ', 1)
        interval = 60
        text     = content
        if len(parts2) == 2 and parts2[1].isdigit():
            interval = int(parts2[1])
            text     = parts2[0]

        reply_msg  = await event.get_reply_message()
        source_msg = reply_msg if reply_msg else event.message

        entities_data = []
        if source_msg and source_msg.entities:
            for ent in source_msg.entities:
                if isinstance(ent, types.MessageEntityCustomEmoji):
                    entities_data.append({'type': 'custom_emoji', 'offset': ent.offset,
                                          'length': ent.length, 'document_id': ent.document_id})
                elif isinstance(ent, types.MessageEntityBold):
                    entities_data.append({'type': 'bold', 'offset': ent.offset, 'length': ent.length})
                elif isinstance(ent, types.MessageEntityItalic):
                    entities_data.append({'type': 'italic', 'offset': ent.offset, 'length': ent.length})
                elif isinstance(ent, types.MessageEntityCode):
                    entities_data.append({'type': 'code', 'offset': ent.offset, 'length': ent.length})

        media_path = None
        if reply_msg and reply_msg.media:
            await event.edit("Rasm saqlanmoqda...")
            media_path = await self.download_media_from_message(reply_msg)

        self.state['auto_text']['text']       = text
        self.state['auto_text']['interval']   = interval
        self.state['auto_text']['media_path'] = media_path
        self.state['auto_text']['entities']   = entities_data if entities_data else None
        save_state(self.state, self.index)

        info = "Matn saqlandi\n{}\nInterval: {}s\n".format(text[:80], interval)
        if media_path:
            info += "Rasm: saqlandi\n"
        if entities_data:
            prem = sum(1 for e in entities_data if e['type'] == 'custom_emoji')
            if prem:
                info += "Premium emoji: {} ta\n".format(prem)
        info += "\nGuruhlarni tanlash: .settextgroup"
        await event.edit(info)

    async def cmd_settextgroup(self, event):
        groups = await self.get_all_groups()
        if not groups:
            await event.edit("Hech qanday guruh topilmadi")
            return
        text = "GURUHLAR (Text uchun)\n\n"
        for g in groups[:50]:
            text += "- {}\n  ID: {}\n".format(g['name'], g['id'])
        self.state['auto_text']['groups'] = [str(g['id']) for g in groups]
        self.state['auto_text']['active'] = True
        save_state(self.state, self.index)
        if self._auto_text_task:
            self._auto_text_task.cancel()
        self._auto_text_task = asyncio.create_task(self._auto_text_loop())
        await event.edit(text)

    async def cmd_excludetext(self, event, parts):
        if len(parts) < 2 or parts[1] == '0':
            self.state['auto_text']['excluded_groups'] = []
            save_state(self.state, self.index)
            await event.edit("Barcha guruhlarga text yuboriladi")
            return
        ids = [x.strip() for x in ' '.join(parts[1:]).split(',')]
        self.state['auto_text']['excluded_groups'] = ids
        save_state(self.state, self.index)
        await event.edit("{} ta guruh chiqarib tashlandi".format(len(ids)))

    async def cmd_stopauto(self, event):
        self.state['auto_post']['active'] = False
        self.state['auto_text']['active'] = False
        save_state(self.state, self.index)
        if self._auto_post_task:
            self._auto_post_task.cancel()
            self._auto_post_task = None
        if self._auto_text_task:
            self._auto_text_task.cancel()
            self._auto_text_task = None
        await event.edit("Barcha auto xabarlar toxtatildi")

    async def cmd_deleteposts(self, event):
        await event.edit("O'chirilmoqda...")
        total  = 0
        errors = 0
        all_sent = {}
        for gid, ids in self.state['auto_post'].get('sent_messages', {}).items():
            all_sent[gid] = list(ids)
        for gid, ids in self.state['auto_text'].get('sent_messages', {}).items():
            if gid in all_sent:
                all_sent[gid] = list(set(all_sent[gid] + ids))
            else:
                all_sent[gid] = list(ids)
        for gid_str, msg_ids in all_sent.items():
            try:
                entity = await self.client.get_entity(int(gid_str))
                for mid in msg_ids:
                    try:
                        await self.client.delete_messages(entity, mid)
                        total += 1
                        await asyncio.sleep(0.3)
                    except Exception:
                        errors += 1
            except Exception as e:
                logger.warning("Guruh {} o'chirishda xatolik: {}".format(gid_str, e))
                errors += 1
        self.state['auto_post']['sent_messages'] = {}
        self.state['auto_text']['sent_messages'] = {}
        save_state(self.state, self.index)
        await event.edit("O'chirildi: {} ta\nXatolik: {} ta".format(total, errors))

    async def cmd_online(self, event):
        self.state['online'] = True
        save_state(self.state, self.index)
        if self._online_task:
            self._online_task.cancel()
        self._online_task = asyncio.create_task(self._online_loop())
        await event.edit("24/7 Online yoqildi")

    async def cmd_stoponline(self, event):
        self.state['online'] = False
        save_state(self.state, self.index)
        if self._online_task:
            self._online_task.cancel()
            self._online_task = None
        try:
            await self.client(functions.account.UpdateStatusRequest(offline=True))
        except Exception:
            pass
        await event.edit("Online o'chirildi")

    async def cmd_stats(self, event):
        bal    = await self.get_balance()
        uptime = int(time.time() - self.start_time)
        h      = uptime // 3600
        m      = (uptime % 3600) // 60
        pc     = self.state['auto_post']
        tc     = self.state['auto_text']
        ts     = sum(len(v) for v in pc['sent_messages'].values())
        ts    += sum(len(v) for v in tc['sent_messages'].values())
        has_media = "HA" if tc.get('media_path') and os.path.exists(tc.get('media_path', '')) else "YOQ"
        has_prem  = "HA" if tc.get('entities') else "YOQ"
        pc_active = "HA" if pc['active'] else "YOQ"
        tc_active = "HA" if tc['active'] else "YOQ"
        on_active = "HA" if self.state['online'] else "YOQ"
        pc_url    = pc['url'] if pc['url'] else "Yoq"
        stats_text = (
            "STATISTIKA  {}\n\n"
            "{} (ID: {})\n"
            "Balans: {}\n"
            "Ishlagan vaqt: {}h {}m\n\n"
            "Auto post: {}\n"
            "URL: {}\n"
            "Guruhlar: {} ta | Interval: {}s\n\n"
            "Auto text: {}\n"
            "Rasm: {} | Premium emoji: {}\n"
            "Guruhlar: {} ta | Interval: {}s\n\n"
            "Online: {}\n"
            "Jami yuborilgan: {} ta xabar"
        ).format(
            self.tag,
            self.me.first_name, self.me.id,
            bal,
            h, m,
            pc_active,
            pc_url,
            len(pc['groups']), pc['interval'],
            tc_active,
            has_media, has_prem,
            len(tc['groups']), tc['interval'],
            on_active,
            ts
        )
        await event.edit(stats_text)

    async def cmd_stop(self, event):
        await event.edit("Bot toxtatilmoqda...")
        await asyncio.sleep(1)
        sys.exit(0)

    async def handle_message(self, event):
        try:
            if not await self.is_saved(event):
                return
            msg = event.message.text
            if not msg or not msg.startswith('.'):
                return
            parts = msg.split()
            cmd   = parts[0].lower()

            if cmd == '.help':
                await self.cmd_help(event)
            elif cmd == '.accounts':
                await self.cmd_accounts(event)
            elif cmd in ('.gifts', '.gift'):
                await self.cmd_gifts(event)
            elif cmd in ('.balance', '.balans', '.stars'):
                await self.cmd_balance(event)
            elif cmd in ('.buy', '.send'):
                await self.cmd_buy(event, parts)
            elif cmd == '.setpost':
                await self.cmd_setpost(event, parts)
            elif cmd == '.setgroup':
                await self.cmd_setgroup(event)
            elif cmd == '.excludepost':
                await self.cmd_excludepost(event, parts)
            elif cmd == '.settext':
                await self.cmd_settext(event, msg)
            elif cmd == '.settextgroup':
                await self.cmd_settextgroup(event)
            elif cmd == '.excludetext':
                await self.cmd_excludetext(event, parts)
            elif cmd == '.stopauto':
                await self.cmd_stopauto(event)
            elif cmd == '.deleteposts':
                await self.cmd_deleteposts(event)
            elif cmd == '.online':
                await self.cmd_online(event)
            elif cmd == '.stoponline':
                await self.cmd_stoponline(event)
            elif cmd == '.stats':
                await self.cmd_stats(event)
            elif cmd == '.stop':
                await self.cmd_stop(event)

        except Exception as e:
            logger.error("{} Handler xatolik: {}".format(self.tag, e))
            try:
                await event.edit("Xatolik: {}".format(e))
            except Exception:
                pass

    async def start(self):
        print(Fore.CYAN + "\n[Akkaunt #{}] Ulanilmoqda...".format(self.index))
        phone = input("[#{}] Telefon raqam (+998...): ".format(self.index)).strip()

        self.client = TelegramClient(
            self.session_name, self.api_id, self.api_hash,
            system_version='4.16.30-vxCUSTOM'
        )
        await self.client.start(phone=phone)
        self.me = await self.client.get_me()
        print(Fore.GREEN + "[#{}] Xush kelibsiz, {}! (ID: {})".format(self.index, self.me.first_name, self.me.id))

        if self.state['online']:
            self._online_task = asyncio.create_task(self._online_loop())
        if self.state['auto_post']['active'] and self.state['auto_post']['groups']:
            self._auto_post_task = asyncio.create_task(self._auto_post_loop())
        if self.state['auto_text']['active'] and self.state['auto_text']['groups']:
            self._auto_text_task = asyncio.create_task(self._auto_text_loop())

        @self.client.on(events.NewMessage(outgoing=True))
        async def handler(event):
            await self.handle_message(event)

        return self.client


async def main():
    print(Fore.CYAN + "=" * 52)
    print(Fore.CYAN + "   TELEGRAM USERBOT v10.0  —  MULTI ACCOUNT")
    print(Fore.CYAN + "=" * 52)

    result = setup_accounts()
    if not isinstance(result, tuple):
        print(Fore.RED + "Chiqildi.")
        return
    accounts, selected_indices = result

    bots    = []
    clients = []
    for idx in selected_indices:
        acc = accounts[idx]
        bot = AccountBot(api_id=acc['api_id'], api_hash=acc['api_hash'], account_index=idx)
        try:
            client = await bot.start()
            bots.append(bot)
            clients.append(client)
        except Exception as e:
            print(Fore.RED + "[#{}] Ulanishda xatolik: {}".format(idx, e))

    if not clients:
        print(Fore.RED + "Hech qanday akkaunt ulana olmadi!")
        return

    print(Fore.GREEN + "\n{} ta akkaunt ishga tushdi!".format(len(clients)))
    print(Fore.CYAN + "Saved Messages ga .help yozing\n")

    await asyncio.gather(*[c.run_until_disconnected() for c in clients])


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(Fore.RED + "\nBot toxtatildi!")
    except Exception as e:
        logger.error("Kutilmagan xatolik: {}".format(e))
        print(Fore.RED + "Xatolik: {}".format(e))
ENDOFFILE