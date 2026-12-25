"""KuttuBot extras (ported from KuttuBot-Go):
   /link    movie post card with Trailer / More Info / Click Here to Download
   /dbstats database size + low-space warning
   /request + 📥 Request button on spell-check / not-found
   fuzzy title suggestions from your own files
   auto "/" menu (set_bot_commands) and IMDB template fixer
"""
import re
import asyncio
import logging
import difflib
from urllib.parse import quote_plus

from pyrogram import Client, filters, enums
from pyrogram.types import (
    InlineKeyboardButton, InlineKeyboardMarkup, BotCommand,
    BotCommandScopeDefault, BotCommandScopeAllChatAdministrators, BotCommandScopeChat,
)

from info import ADMINS, LOG_CHANNEL, REQUEST_CHANNEL, DB_QUOTA_MB, DB_WARN_MB
from database.ia_filterdb import Media, get_search_results
from database.users_chats_db import db
from utils import temp, get_poster, get_size

logger = logging.getLogger(__name__)
HTML = enums.ParseMode.HTML


def esc(s) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ══════════════════════════════════════════════════════════════════════════════
#  IMDB TEMPLATE FIXER   <a href=URL> -> <a href="URL">,  [t](u) -> <a>,  **x** -> <b>
# ══════════════════════════════════════════════════════════════════════════════
_RE_HREF = re.compile(r"""<a\s+href=([^\s"'>]+)\s*>""", re.I)
_RE_MDLINK = re.compile(r"\[([^\]\n]+)\]\((https?://[^)\s]+)\)")
_RE_MDBOLD = re.compile(r"\*\*([^*\n]+)\*\*")


def fix_template(tpl: str) -> str:
    tpl = _RE_HREF.sub(r'<a href="\1">', tpl)
    tpl = _RE_MDLINK.sub(r'<a href="\2">\1</a>', tpl)
    return _RE_MDBOLD.sub(r"<b>\1</b>", tpl)


# ══════════════════════════════════════════════════════════════════════════════
#  /link <movie name>
# ══════════════════════════════════════════════════════════════════════════════
_LANGS = {
    "hindi": "Hindi", "hin": "Hindi", "tamil": "Tamil", "tam": "Tamil", "telugu": "Telugu", "tel": "Telugu",
    "malayalam": "Malayalam", "mal": "Malayalam", "kannada": "Kannada", "kan": "Kannada",
    "english": "English", "eng": "English", "bengali": "Bengali", "ben": "Bengali",
    "marathi": "Marathi", "mar": "Marathi", "punjabi": "Punjabi", "pun": "Punjabi",
}
_RE_LANG = re.compile(r"\b(" + "|".join(_LANGS) + r")\b", re.I)


def deep_slug(s: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s[:50].strip("-")


def audio_from(files) -> str:
    out = []
    for f in files:
        name = re.sub(r"[._\-\[\]()+,]+", " ", f.file_name or "")
        for w in _RE_LANG.findall(name):
            n = _LANGS[w.lower()]
            if n not in out:
                out.append(n)
    return ", ".join(out[:6]) if out else "N/A"


def _hashtags(genres) -> str:
    if isinstance(genres, str):
        genres = genres.split(",")
    tags = ["#" + re.sub(r"[^\w]+", "", g.strip()) for g in (genres or []) if re.sub(r"[^\w]+", "", g.strip())]
    return " ".join(tags) or "N/A"


def _clean_list(v) -> str:
    parts = [x.strip() for x in str(v or "").split(",") if x.strip() and x.strip() != "N/A"]
    return ", ".join(parts) or "N/A"


def link_caption(info, fallback_title: str, audio: str) -> str:
    title, year, kind = fallback_title, "", "#MOVIE"
    rating = genres = director = cast = "N/A"
    plot = ""
    if info:
        title = info.get("title") or title
        year = str(info.get("year") or "")
        if year == "N/A":
            year = ""
        if "series" in str(info.get("kind", "")).lower() or "tv" in str(info.get("kind", "")).lower():
            kind = "#SERIES"
        r = str(info.get("rating") or "")
        rating = f"{r}/10" if r and r != "N/A" else "N/A"
        genres = _hashtags(info.get("genres"))
        director = _clean_list(info.get("director"))
        cast = _clean_list(info.get("cast"))
        plot = info.get("plot") or ""
        if plot == "N/A":
            plot = ""
    head = f"✅ <b>{esc(title.strip())}" + (f" ({esc(year)})" if year else "") + f"</b> {kind}"
    cap = (f"{head}\n\n<blockquote>🎙 <b>Audio:</b> {esc(audio)}</blockquote>\n\n"
           f"🌟 <b>Rating:</b> <code>{esc(rating)}</code>\n"
           f"🎭 <b>Genres:</b> {esc(genres)}\n"
           f"🎥 <b>Directors:</b> <code>{esc(director)}</code>\n"
           f"👥 <b>Cast:</b> <code>{esc(cast)}</code>")
    plot = plot.strip()
    if plot:
        room = 1000 - len(re.sub(r"<[^>]+>", "", cap)) - 20          # caption limit 1024
        if room > 60:
            if len(plot) > room:
                plot = plot[:room - 1] + "…"
            cap += f"\n\n<blockquote>📜 <b>Story:</b> {esc(plot)}</blockquote>"
    return cap


@Client.on_message(filters.command("link") & filters.user(ADMINS))
async def link_cmd(client, message):
    query = " ".join(message.command[1:]).strip()
    if not query:
        return await message.reply_text(
            "<b>❗ No Movie Name Provided!</b>\n\n<blockquote>📌 <b>Usage:</b>  <code>/link &lt;movie name&gt;</code>\n\n"
            "📎 <b>Example:</b>\n   <code>/link hail mary</code>\n   <code>/link kgf chapter 2 2022</code></blockquote>",
            parse_mode=HTML)
    slug = deep_slug(query)
    if not slug:
        return await message.reply_text("❌ Use letters or numbers in the movie name.")
    wait = await message.reply_text("<b>⏳ Building post...</b>", parse_mode=HTML)
    try:
        files, _, total = await get_search_results(query.lower(), max_results=10, offset=0, filter=True)
        audio = audio_from(files)
        try:
            info = await get_poster(query.lower(), file=files[0].file_name if files else None)
        except Exception as e:
            logger.warning(f"/link poster lookup failed: {e}")
            info = None
        link = f"https://t.me/{temp.U_NAME}?start=getfile-{slug}"
        title = (info or {}).get("title") or query.title()
        year = str((info or {}).get("year") or "")
        yt = quote_plus(f"{title} {'' if year == 'N/A' else year} official trailer".strip())
        row1 = [InlineKeyboardButton("▶️ Trailer", url=f"https://www.youtube.com/results?search_query={yt}")]
        if info and info.get("url"):
            row1.append(InlineKeyboardButton("ℹ️ More Info", url=info["url"]))
        kb = InlineKeyboardMarkup([row1, [InlineKeyboardButton("📥 Click Here to Download 📥", url=link)]])
        cap = link_caption(info, title, audio)
        poster = (info or {}).get("poster")
        sent = False
        if poster:
            try:
                await message.reply_photo(poster, caption=cap, reply_markup=kb, parse_mode=HTML, quote=False)
                sent = True
            except Exception as e:
                logger.warning(f"/link photo failed: {e}")
        if not sent:
            await message.reply_text(cap, reply_markup=kb, parse_mode=HTML, disable_web_page_preview=True, quote=False)
        note = f"<b>🔗 Download link</b>\n<code>{link}</code>\n\n"
        note += (f"📁 <b>{total}</b> file(s) match." if total else
                 "⚠️ <b>No files found</b> for this name yet. The link will show \"not found\" until you index it.")
        await message.reply_text(
            note, parse_mode=HTML, disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton(
                "📤 Share This Link", url=f"https://telegram.me/share/url?url={quote_plus(link)}")]]))
    except Exception as e:
        logger.exception(e)
        await message.reply_text("<b>⚠️ Something went wrong!</b>\n\n<blockquote>Try again or check the logs.</blockquote>",
                                 parse_mode=HTML)
    finally:
        try:
            await wait.delete()
        except Exception:
            pass


# ══════════════════════════════════════════════════════════════════════════════
#  /dbstats  + low space watch
# ══════════════════════════════════════════════════════════════════════════════
def _mb(b) -> float:
    return b / (1024 * 1024)


async def db_stats_text() -> str:
    st = await db.db.command("dbstats")
    data, storage, index = st.get("dataSize", 0), st.get("storageSize", 0), st.get("indexSize", 0)
    used = _mb(storage + index)
    files = await Media.count_documents()
    users = await db.total_users_count()
    chats = await db.total_chat_count()
    pct = min(100, int(used * 100 / DB_QUOTA_MB)) if DB_QUOTA_MB else 0
    bar = "█" * (pct // 10) + "░" * (10 - pct // 10)
    free = DB_QUOTA_MB - int(used)
    warn = "\n\n⚠️ <b>Low space!</b> Time to add a 2nd database or clean files." if free < DB_WARN_MB else ""
    return (f"<b>🗄 Database Stats</b>\n\n<b>📁 Files:</b> <code>{files}</code>\n<b>👤 Users:</b> <code>{users}</code>\n"
            f"<b>👥 Chats:</b> <code>{chats}</code>\n\n<b>💾 Data:</b> <code>{_mb(data):.1f} MB</code>\n"
            f"<b>📦 Storage:</b> <code>{_mb(storage):.1f} MB</code>\n<b>🔎 Indexes:</b> <code>{_mb(index):.1f} MB</code>\n\n"
            f"<b>Used:</b> <code>{used:.1f} / {DB_QUOTA_MB} MB</code>\n<code>{bar} {pct}%</code>\n"
            f"<b>🟢 Free:</b> <code>{free} MB</code>{warn}"), free


@Client.on_message(filters.command("dbstats") & filters.user(ADMINS))
async def dbstats_cmd(client, message):
    try:
        text, _ = await db_stats_text()
    except Exception as e:
        return await message.reply_text(f"❌ Could not read database stats: {e}")
    await message.reply_text(text, parse_mode=HTML)


async def db_watch(client):
    """Every 6 h: warn admins once a day while free space is under DB_WARN_MB."""
    last = 0.0
    loop = asyncio.get_event_loop()
    while True:
        await asyncio.sleep(6 * 3600)
        try:
            text, free = await db_stats_text()
            if free >= DB_WARN_MB or loop.time() - last < 20 * 3600:
                continue
            last = loop.time()
            try:
                await client.send_message(LOG_CHANNEL, text, parse_mode=HTML)
            except Exception:
                for a in ADMINS:
                    try:
                        await client.send_message(a, text, parse_mode=HTML)
                    except Exception:
                        pass
        except Exception as e:
            logger.warning(f"db_watch: {e}")


# ══════════════════════════════════════════════════════════════════════════════
#  /request  +  📥 Request button
# ══════════════════════════════════════════════════════════════════════════════
_REQ_LAST: dict = {}
REQ_Q: dict = {}      # "chat:msg" -> searched text


def remember_req(msg) -> None:
    """Call before showing spell-check / not-found so the Request button knows the text."""
    q = (msg.text or "").strip()
    REQ_Q[f"{msg.chat.id}:{msg.id}"] = q
    while len(REQ_Q) > 250:
        REQ_Q.pop(next(iter(REQ_Q)))


def req_button(user_id: int, msg_id: int) -> list:
    return [InlineKeyboardButton("📥 Request this movie", callback_data=f"rq#{user_id}#{msg_id}")]


async def submit_request(client, chat_id, msg_id, user, chat_title, name):
    name = name.strip()[:100]
    if not REQUEST_CHANNEL:
        return False, "❌ Requests are not enabled. Ask the admin to set REQUEST_CHANNEL."
    now = asyncio.get_event_loop().time()
    if now - _REQ_LAST.get(user.id, -999) < 60:
        return False, "⏳ Wait a minute before sending another request."
    _REQ_LAST[user.id] = now
    txt = (f"<b>📥 New Request</b>\n\n<b>🎬 Name:</b> <code>{esc(name)}</code>\n"
           f"<b>👤 By:</b> {user.mention} (<code>{user.id}</code>)\n<b>💬 From:</b> {esc(chat_title or 'Private chat')}")
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Added", callback_data=f"reqy#{user.id}#{chat_id}#{msg_id}"),
        InlineKeyboardButton("❌ Not available", callback_data=f"reqn#{user.id}#{chat_id}#{msg_id}"),
    ]])
    try:
        await client.send_message(REQUEST_CHANNEL, txt, reply_markup=kb, parse_mode=HTML)
    except Exception as e:
        logger.warning(f"request send failed: {e}")
        return False, "❌ Could not send your request. Try again later."
    return True, "✅ Request sent to admins. You will get a message when it is added."


@Client.on_message(filters.command(["request", "req"]) & (filters.group | filters.private))
async def request_cmd(client, message):
    if not message.from_user:
        return
    name = " ".join(message.command[1:]).strip()
    if not name:
        return await message.reply_text("<b>Usage:</b> <code>/request Movie Name Year</code>", parse_mode=HTML)
    ok, note = await submit_request(client, message.chat.id, message.id, message.from_user,
                                    message.chat.title, name)
    await message.reply_text(note)


@Client.on_callback_query(filters.regex(r"^rq#"), group=-1)
async def request_button_cb(client, query):
    try:
        _, user, orig = query.data.split("#")
        if int(user) and int(user) != query.from_user.id:
            return await query.answer("Request for yourself 🙂", show_alert=True)
        q = REQ_Q.get(f"{query.message.chat.id}:{orig}")
        if not q:
            return await query.answer("Too old. Send the name again or use /request Name", show_alert=True)
        ok, note = await submit_request(client, query.message.chat.id, int(orig), query.from_user,
                                        query.message.chat.title, q)
        await query.answer(note, show_alert=True)
        if ok:
            try:
                await query.message.delete()
            except Exception:
                pass
    finally:
        query.stop_propagation()   # keep the generic callback handler out of it


@Client.on_callback_query(filters.regex(r"^req[yn]#"), group=-1)
async def request_admin_cb(client, query):
    try:
        if query.from_user.id not in ADMINS:
            return await query.answer("Only admins can do this.", show_alert=True)
        kind, uid, chat, mid = query.data.split("#")
        uid, chat, mid = int(uid), int(chat), int(mid)
        done = kind == "reqy"
        status = "✅ <b>Marked as added</b>" if done else "❌ <b>Marked as not available</b>"
        note = ("✅ Your request has been <b>added</b>. Search for it now!" if done
                else "❌ Sorry, your request is <b>not available</b> right now.")
        try:
            await query.message.edit_text(f"<b>📥 Request closed</b>\n\n{status} by {query.from_user.mention}",
                                          parse_mode=HTML)
        except Exception:
            pass
        await query.answer("Done")
        try:
            await client.send_message(uid, note, parse_mode=HTML)
        except Exception:
            try:
                await client.send_message(chat, f"<a href='tg://user?id={uid}'>User</a> {note}",
                                          reply_to_message_id=mid, parse_mode=HTML)
            except Exception:
                pass
    finally:
        query.stop_propagation()   # keep the generic callback handler out of it


# ══════════════════════════════════════════════════════════════════════════════
#  FUZZY: close titles that really exist in our files
# ══════════════════════════════════════════════════════════════════════════════
async def own_titles(query: str, n: int = 4) -> list:
    from plugins.posters import parse_name
    q = re.sub(r"\s+", " ", query.lower()).strip()
    q = (parse_name(q).get("title") or q).lower().strip()
    if len(q) < 4:
        return []
    pre = re.escape(q[:3])
    try:
        cur = Media.collection.find({"file_name": {"$regex": r"(^|[\s\.\+\-_\[\(])" + pre, "$options": "i"}},
                                    {"file_name": 1}).limit(600)
        rows = await cur.to_list(length=600)
    except Exception as e:
        logger.warning(f"own_titles: {e}")
        return []
    limit = max(2, len(q) // 3)
    seen, cands = set(), []
    for r in rows:
        t = (parse_name(r.get("file_name", "")).get("title") or "").lower().strip()
        if not t or t in seen:
            continue
        seen.add(t)
        d = _lev(q, t)
        if len(t) > len(q):
            d = min(d, _lev(q, t[:len(q)]) + 1)
        if 0 < d <= limit:
            cands.append((d, t))
    cands.sort()
    return [" ".join(w.capitalize() for w in t.split()) for _, t in cands[:n]]


def _lev(a: str, b: str) -> int:
    if not a:
        return len(b)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


# ══════════════════════════════════════════════════════════════════════════════
#  "/" MENU  (replaces BotFather /setcommands)
# ══════════════════════════════════════════════════════════════════════════════
USER, GROUP_ADMIN, BOT_ADMIN = 0, 1, 2
COMMAND_TABLE = [
    ("start", "Start the bot", USER), ("app", "Open the movie mini app", USER), ("usage", "Live memory and uptime", USER), ("movies", "Latest movies", USER), ("series", "Latest series", USER),
    ("imdb", "Movie / series details from IMDb", USER), ("request", "Request a movie or series", USER),
    ("mediainfo", "Media info of a file or link", USER), ("id", "Show your or a chat id", USER),
    ("info", "Show user info", USER), ("ping", "Check bot speed", USER), ("stats", "Bot status", USER),
    ("settings", "Group settings", GROUP_ADMIN), ("set_template", "Set the IMDb caption template", GROUP_ADMIN), ("connect", "Connect a group to PM", GROUP_ADMIN),
    ("disconnect", "Disconnect a group", GROUP_ADMIN), ("connections", "List connected groups", GROUP_ADMIN),
    ("filter", "Add a manual filter", GROUP_ADMIN), ("filters", "List manual filters", GROUP_ADMIN),
    ("del", "Delete one filter", GROUP_ADMIN), ("delall", "Delete all filters", GROUP_ADMIN),
    ("dbstats", "Database size and free space", BOT_ADMIN), ("logs", "Get the bot log file", BOT_ADMIN),
    ("link", "Make a movie post with download link", BOT_ADMIN), ("broadcast", "Broadcast to all users", BOT_ADMIN),
    ("users", "List users", BOT_ADMIN), ("chats", "List chats", BOT_ADMIN), ("ban", "Ban a user", BOT_ADMIN),
    ("unban", "Unban a user", BOT_ADMIN), ("leave", "Leave a chat", BOT_ADMIN),
    ("disable", "Disable a chat", BOT_ADMIN), ("enable", "Enable a chat", BOT_ADMIN),
    ("delete", "Delete indexed files by reply", BOT_ADMIN), ("deleteall", "Delete all indexed files", BOT_ADMIN),
    ("channel", "Indexed channels", BOT_ADMIN), ("setskip", "Set the index skip number", BOT_ADMIN),
    ("restart", "Restart the bot", BOT_ADMIN),
    ("approve_on", "Auto-approve join requests: on", BOT_ADMIN), ("approve_off", "Auto-approve join requests: off", BOT_ADMIN),
    ("approve_status", "Auto-approve status", BOT_ADMIN), ("welcome_on", "Welcome DM: on", BOT_ADMIN),
    ("welcome_off", "Welcome DM: off", BOT_ADMIN),
]


def _cmds(level):
    return [BotCommand(n, d) for n, d, lv in COMMAND_TABLE if lv <= level]


async def set_commands(client):
    async def put(cmds, scope, what):
        try:
            await client.set_bot_commands(cmds, scope=scope)
        except Exception as e:
            logger.warning(f"set commands ({what}) failed: {e}")
    await put(_cmds(USER), BotCommandScopeDefault(), "default")
    await put(_cmds(GROUP_ADMIN), BotCommandScopeAllChatAdministrators(), "group admins")
    for a in ADMINS:
        if isinstance(a, int):
            await put(_cmds(BOT_ADMIN), BotCommandScopeChat(a), f"admin {a}")
    logger.info("bot commands menu updated")
