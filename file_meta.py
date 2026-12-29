"""Quality / audio language / subtitle info read from a file name (caption only as a fallback).
Used by CUSTOM_FILE_CAPTION placeholders {quality} {lang} {sub}."""
import re

_SEP = re.compile(r"[._\-\[\]()+,|/]+")
_RES = re.compile(r"\b(2160p|4k|uhd|1440p|1080p|720p|576p|540p|480p|360p|240p)\b", re.I)
_SRC = re.compile(r"\b(blu ?ray|bdrip|brrip|web ?dl|web ?rip|hdrip|hdtv|dvd ?rip|dvd ?scr|pre ?dvd|hdts|hd ?cam|cam ?rip|"
                  r"hdcam|tele ?sync|predvd|ds ?np|amzn|nf|hotstar|zee5|sonyliv)\b", re.I)
_SUB_ENG = re.compile(r"\b(e ?subs?|eng(lish)? ?subs?(titles?)?)\b", re.I)
_SUB_MULTI = re.compile(r"\b(m ?subs?|multi ?subs?(titles?)?)\b", re.I)
_SUB_LANG = re.compile(r"\b(hindi|tamil|telugu|malayalam|kannada|bengali|arabic|spanish|french|german|indonesian|"
                       r"portuguese|russian) ?subs?(titles?)?\b", re.I)
_SUB_ANY = re.compile(r"\b(subs?|subbed|subtitles?|hc|hardsubs?)\b", re.I)
_LANG = re.compile(r"\b(hindi|tamil|telugu|malayalam|kannada|english|bengali|marathi|punjabi|gujarati|bhojpuri|urdu|"
                   r"korean|japanese|chinese|mandarin|spanish|french|german|russian|arabic|thai|hin|tam|tel|mal|kan|"
                   r"eng|kor|jap|chi)\b", re.I)
_DUAL = re.compile(r"\b(dual|multi) ?audio\b", re.I)
_SHORT = {"hin": "Hindi", "tam": "Tamil", "tel": "Telugu", "mal": "Malayalam", "kan": "Kannada", "eng": "English",
          "kor": "Korean", "jap": "Japanese", "chi": "Chinese"}
_SRC_NICE = {"bluray": "BluRay", "bdrip": "BDRip", "brrip": "BRRip", "webdl": "WEB-DL", "webrip": "WEBRip",
             "hdrip": "HDRip", "hdtv": "HDTV", "dvdrip": "DVDRip", "dvdscr": "DVDScr", "predvd": "PreDVD",
             "hdts": "HDTS", "hdcam": "HDCAM", "camrip": "CAMRip", "telesync": "TeleSync", "dsnp": "Disney+",
             "amzn": "Amazon", "nf": "Netflix", "hotstar": "Hotstar", "zee5": "ZEE5", "sonyliv": "SonyLIV"}


def _word(w: str) -> str:
    w = w.lower()
    return _SHORT.get(w) or w.capitalize()


def _quality(s: str) -> str:
    parts = []
    m = _RES.search(s)
    if m:
        r = m.group(1).lower()
        parts.append(r.upper() if r in ("4k", "uhd") else r)
    m = _SRC.search(s)
    if m:
        k = m.group(1).lower().replace(" ", "")
        parts.append(_SRC_NICE.get(k, k))
    return " ".join(parts) or "N/A"


def _scan(text):
    s = " ".join(_SEP.sub(" ", text or "").split())
    q = _quality(s)
    sub = ""
    if _SUB_MULTI.search(s):
        sub = "Multi"
    elif _SUB_LANG.search(s):
        sub = _word(_SUB_LANG.search(s).group(1))
    elif _SUB_ENG.search(s):
        sub = "English"
    elif _SUB_ANY.search(s):
        sub = "Yes"
    for rx in (_SUB_MULTI, _SUB_LANG, _SUB_ENG):     # "Eng Sub" must not count as English audio
        s = rx.sub(" ", s)
    langs = []
    for w in _LANG.findall(s):
        n = _word(w)
        if n not in langs:
            langs.append(n)
    lang = ", ".join(langs[:6])
    if not lang and _DUAL.search(s):
        lang = "Dual Audio"
    return q, lang, sub


def file_meta(file_name, caption=None, exact=None) -> dict:
    """-> {'quality':..., 'lang':..., 'sub':...}  (pass with **file_meta(name, caption) to str.format).
    `exact` = what mediainfo really found inside the file (see exact_meta); it wins over the name guess."""
    if exact:
        return {"quality": exact.get("quality") or "N/A", "lang": exact.get("lang") or "N/A",
                "sub": exact.get("sub") or "N/A"}
    q, l, s = _scan(file_name)
    if q == "N/A" or not l or not s:
        cq, cl, cs = _scan(caption)
        q = cq if q == "N/A" else q
        l, s = l or cl, s or cs
    return {"quality": q, "lang": l or "N/A", "sub": s or "N/A"}


# ══════════════════════════════════════════════════════════════════════════════
#  EXACT INFO: read the real tracks with mediainfo (first 6 MB of the file), cache in Mongo
# ══════════════════════════════════════════════════════════════════════════════
import asyncio
import json
import logging
import os
import tempfile
import time

logger = logging.getLogger(__name__)

_ISO = {
    "ta": "Tamil", "tam": "Tamil", "hi": "Hindi", "hin": "Hindi", "en": "English", "eng": "English",
    "te": "Telugu", "tel": "Telugu", "ml": "Malayalam", "mal": "Malayalam", "kn": "Kannada", "kan": "Kannada",
    "bn": "Bengali", "ben": "Bengali", "mr": "Marathi", "mar": "Marathi", "pa": "Punjabi", "pan": "Punjabi",
    "gu": "Gujarati", "guj": "Gujarati", "ur": "Urdu", "urd": "Urdu", "ko": "Korean", "kor": "Korean",
    "ja": "Japanese", "jpn": "Japanese", "jap": "Japanese", "zh": "Chinese", "zho": "Chinese", "chi": "Chinese",
    "cmn": "Chinese", "yue": "Cantonese", "es": "Spanish", "spa": "Spanish", "fr": "French", "fre": "French",
    "fra": "French", "de": "German", "ger": "German", "deu": "German", "ru": "Russian", "rus": "Russian",
    "ar": "Arabic", "ara": "Arabic", "th": "Thai", "tha": "Thai", "id": "Indonesian", "ind": "Indonesian",
    "pt": "Portuguese", "por": "Portuguese", "it": "Italian", "ita": "Italian", "tr": "Turkish", "tur": "Turkish",
    "ms": "Malay", "may": "Malay", "msa": "Malay", "vi": "Vietnamese", "vie": "Vietnamese", "he": "Hebrew",
    "heb": "Hebrew", "fa": "Persian", "per": "Persian", "fas": "Persian", "nl": "Dutch", "dut": "Dutch",
    "pl": "Polish", "pol": "Polish", "sv": "Swedish", "swe": "Swedish", "sa": "Sanskrit", "san": "Sanskrit",
    "bho": "Bhojpuri", "ne": "Nepali", "nep": "Nepali", "si": "Sinhala", "sin": "Sinhala",
}


def _track_lang(t: dict) -> str:
    l = re.split(r"[-_]", str(t.get("Language") or "").strip().lower())[0]
    if l in _ISO:
        return _ISO[l]
    if len(l) > 3 and l != "undetermined":
        return l.capitalize()
    title = str(t.get("Title") or "")
    if title:
        _, lg, _ = _scan(title)
        if lg:
            return lg.split(", ")[0]
    return ""


def _res_label(w: int, h: int) -> str:
    w = max(w, h * 16 // 9)                    # 2.39:1 films have a small height but full width
    for lim, name in ((3500, "2160p"), (2500, "1440p"), (1700, "1080p"), (1200, "720p"), (1000, "576p"),
                      (800, "480p"), (600, "360p")):
        if w >= lim:
            return name
    return "240p" if w > 0 else ""


def from_mediainfo(js: str, file_name: str):
    """mediainfo --Output=JSON text -> {'quality','lang','sub'} of what is really inside, or None."""
    try:
        tracks = json.loads(js)["media"]["track"]
    except Exception:
        return None
    w = h = 0
    codec = ""
    a_langs, s_langs = [], []
    n_video = n_audio = n_text = 0
    for t in tracks:
        kind = t.get("@type")
        if kind == "Video":
            n_video += 1
            if n_video == 1:
                try:
                    w, h = int(t.get("Width") or 0), int(t.get("Height") or 0)
                except ValueError:
                    pass
                f = str(t.get("Format") or "").upper()
                codec = {"HEVC": "HEVC", "AVC": "x264"}.get(f, f if f in ("AV1", "VP9") else "")
        elif kind == "Audio":
            n_audio += 1
            l = _track_lang(t)
            if l and l not in a_langs:
                a_langs.append(l)
        elif kind == "Text":
            n_text += 1
            l = _track_lang(t)
            if l and l not in s_langs:
                s_langs.append(l)
    if not n_video and not n_audio:
        return None
    parts = []
    r = _res_label(w, h)
    if r:
        parts.append(r)
    s = " ".join(_SEP.sub(" ", file_name or "").split())
    if _SRC.search(s):
        src = _quality(_SRC.search(s).group(0))
        if src != "N/A":
            parts.append(src)
    if codec:
        parts.append(codec)
    lst = ", ".join(a_langs) or "Unknown"
    lang = "N/A" if not n_audio else ("Dual Audio (%s)" % lst if n_audio == 2 else
                                      "Multi Audio (%s)" % lst if n_audio > 2 else lst)
    sub = "None" if not n_text else (", ".join(s_langs) or "Yes")
    return {"quality": " ".join(parts) or "N/A", "lang": lang, "sub": sub}


# Small in-memory cache (RAM only, nothing is written to the database). Lost on restart.
from collections import OrderedDict
_CACHE = OrderedDict()
_CACHE_MAX = 500            # about 100 KB
_LEGACY_DROPPED = False


async def exact_meta(file_id):
    """What mediainfo found earlier for this file (this run only), else None."""
    global _LEGACY_DROPPED
    if not _LEGACY_DROPPED:                 # remove the cache collection an earlier build may have made
        _LEGACY_DROPPED = True
        try:
            from database.users_chats_db import db
            await db.db["file_meta"].drop()
        except Exception:
            pass
    return _CACHE.get(file_id)


def _cache_put(file_id, meta):
    _CACHE[file_id] = meta
    _CACHE.move_to_end(file_id)
    while len(_CACHE) > _CACHE_MAX:
        _CACHE.popitem(last=False)


_SEM = asyncio.Semaphore(2)        # at most 2 mediainfo reads at once (low memory)
_INFLIGHT = set()
_BAD = {}                          # file id -> time of a failed read; do not retry for a day


def probe_after_send(client, sent, file_id, name, size, raw_caption):
    """Call right after send_cached_media: reads the real tracks in the background, caches them and
    corrects the caption of the message that was just sent."""
    if sent is not None and file_id not in _INFLIGHT and time.time() - _BAD.get(file_id, 0) > 86400:
        asyncio.create_task(_probe(client, sent, file_id, name, size, raw_caption))


async def _probe(client, sent, file_id, name, size, raw_caption):
    from info import CUSTOM_FILE_CAPTION
    _INFLIGHT.add(file_id)
    try:
        async with _SEM:
            if await exact_meta(file_id):
                return                              # already known
            meta = None
            for chunks in (1, 4):                   # 1 MB covers almost every MKV; big MP4 headers get 4 MB
                data = bytearray()
                async for chunk in client.stream_media(sent, limit=chunks):
                    data += chunk
                if not data:
                    break
                tmp = tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(name or "")[1] or ".mkv")
                try:
                    tmp.write(data)
                    tmp.close()
                    proc = await asyncio.create_subprocess_exec(
                        "mediainfo", "--Output=JSON", tmp.name,
                        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
                    out, _ = await asyncio.wait_for(proc.communicate(), timeout=20)
                finally:
                    try:
                        os.remove(tmp.name)         # never leave temp files behind
                    except OSError:
                        pass
                meta = from_mediainfo(out.decode("utf-8", "ignore"), name)
                if meta or len(data) < chunks * 1024 * 1024:
                    break                           # read fine, or the whole file was smaller than the window
            if not meta:
                _BAD[file_id] = time.time()
                if len(_BAD) > 2000:
                    _BAD.pop(next(iter(_BAD)))
                return                              # keep the name-based caption, cache nothing
            _cache_put(file_id, meta)
            if CUSTOM_FILE_CAPTION:
                new_cap = CUSTOM_FILE_CAPTION.format(
                    **meta, file_name=name or "", file_size=size or "", file_caption=raw_caption or "")
                try:
                    await sent.edit_caption(new_cap)
                except Exception as e:             # message deleted / not modified
                    logger.debug(f"probe edit: {e}")
    except Exception as e:
        _BAD[file_id] = time.time()             # e.g. file on another data center: do not retry today
        logger.warning(f"probe {name!r}: {e}")
    finally:
        _INFLIGHT.discard(file_id)
