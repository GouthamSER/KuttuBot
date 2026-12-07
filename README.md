
<!-- KuttuBot README.md -->

<p align="center">
  <img src="https://user-images.githubusercontent.com/97418751/212598655-d7637a29-cba8-4ed6-92a4-6534d394b0f7.jpg" alt="KuttuBot Logo" width="180">
</p>

<h1 align="center">ᴋᴜᴛᴛᴜ ʙᴏᴛ™</h1>

<h3 align="center">
  Currently All Good. No Known Errors 🚀
  <br>
  🚀 Currently Working on the Go Version
  <br>
  <a href="https://github.com/GouthamSER/KuttuBot-Go">Check Out KuttuBot-Go →</a>
</h3>

<p align="center">
  A powerful Telegram Auto-Filter Bot built with
  <a href="https://github.com/pyrogram/pyrogram">Pyrogram</a> and Python.
  <br>
  Index channels · Search files · Manage groups with ease
</p>

<p align="center">
  <a href="https://github.com/GouthamSER/KuttuBot/stargazers"><img src="https://img.shields.io/github/stars/GouthamSER/KuttuBot?style=flat-square&color=yellow" alt="Stars"></a>
  <a href="https://github.com/GouthamSER/KuttuBot/fork"><img src="https://img.shields.io/github/forks/GouthamSER/KuttuBot?style=flat-square&color=orange" alt="Forks"></a>
  <a href="https://github.com/GouthamSER/KuttuBot/"><img src="https://img.shields.io/github/repo-size/GouthamSER/KuttuBot?style=flat-square&color=green" alt="Size"></a>
  <a href="https://github.com/GouthamSER/KuttuBot/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-AGPL-blue" alt="License"></a>
  <img src="https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python" alt="Python">
</p>

<p align="center">
  <a href="https://telegram.dog/im_goutham_josh"><img src="https://img.shields.io/badge/Telegram-Support%20Group-30302f?style=flat&logo=telegram" alt="Support"></a>
  <a href="https://telegram.dog/wudixh15"><img src="https://img.shields.io/badge/Telegram-Updates%20Channel-30302f?style=flat&logo=telegram" alt="Updates"></a>
</p>

---

## 🚀 Project Update

KuttuBot is currently running on Python with Pyrogram. Development is going well, and I'm currently working on the Go version of the project.

- 🐍 **Python Version:** This repository — stable and maintained.
- 🐹 **Go Version:** [KuttuBot-Go](https://github.com/GouthamSER/KuttuBot-Go) — currently under development.

Follow the Go version here: **[GouthamSER/KuttuBot-Go](https://github.com/GouthamSER/KuttuBot-Go)**

---

## ✨ Features

| Feature | Status |
|---|---|
| Auto Filter | ✅ |
| Manual Filter | ✅ |
| IMDb Info & Search (imdbio → OMDb backup) | ✅ |
| 🎬 Telegram Mini App (poster grid, search, send to PM) | ✅ |
| 🌐 Public Website (posters, search, one-tap Telegram delivery) | ✅ |
| Multi-select & Send All with ✅ ticks | ✅ |
| Auto-Delete of Sent Files (+ "Delete Now" button) | ✅ |
| Full, Untrimmed File Names | ✅ |
| Inline Search | ✅ |
| Spelling Check & Suggestions | ✅ |
| Language & Quality Filters | ✅ |
| File Store with Auto-Delete | ✅ |
| Fast Broadcast to All Users | ✅ |
| Index Channels | ✅ |
| Admin Commands | ✅ |
| Group Connection via PM | ✅ |
| Ban / Unban Users & Chats | ✅ |
| User & Chat Statistics | ✅ |
| Protect Content | ✅ |
| Force Subscribe Channel Check | ✅ |
| Auto Approve Join Requests | ✅ |
| Per-Group Settings | ✅ |
| 24-Hour Auto Restart | ✅ |

---

## ⚙️ Configuration

Copy `sample_info.py` → `info.py` and fill in your values, **or** set them as environment variables for cloud deployments.

### 🔴 Required Variables

| Variable | Description |
|---|---|
| `BOT_TOKEN` | Get from [@BotFather](https://telegram.dog/BotFather) |
| `API_ID` | Get from [my.telegram.org](https://my.telegram.org/apps) |
| `API_HASH` | Get from [my.telegram.org](https://my.telegram.org/apps) |
| `CHANNELS` | Username or ID of channels to index (space-separated) |
| `ADMINS` | Username or ID of bot admins (space-separated) |
| `DATABASE_URI` | MongoDB connection URI — [get one free](https://www.mongodb.com) |
| `DATABASE_NAME` | Name of your MongoDB database |
| `LOG_CHANNEL` | Channel ID for bot activity logs (bot must be admin) |

### 🟡 Optional Variables

| Variable | Default | Description |
|---|---|---|
| `PICS` | Telegra.ph URLs | Space-separated image links shown on `/start` |
| `FILE_STORE_CHANNEL` | — | Channel IDs for file store links (space-separated) |
| `AUTH_CHANNEL` | — | Force-subscribe channel ID |
| `AUTH_USERS` | — | Extra user IDs with admin access |
| `AUTH_GROUP` | — | Allowed group IDs (space-separated) |
| `CACHE_TIME` | `300` | Inline query cache time (seconds) |
| `CUSTOM_FILE_CAPTION` | Script default | Caption template for sent files |
| `BATCH_FILE_CAPTION` | Built-in | Caption used in batch file links |
| `IMDB_TEMPLATE` | Built-in | Template for IMDb result messages |
| `IMDB` | `False` | Show IMDb info on search results |
| `LONG_IMDB_DESCRIPTION` | `False` | Use full plot instead of short summary |
| `SINGLE_BUTTON` | `True` | Show filename + size in one button |
| `P_TTI_SHOW_OFF` | `True` | Redirect users to bot PM instead of sending file in group |
| `SPELL_CHECK_REPLY` | `True` | Suggest similar titles when file not found |
| `MAX_LIST_ELM` | `None` | Limit cast/crew list length in IMDb template |
| `PROTECT_CONTENT` | `False` | Enable forward-protection on sent files |
| `PUBLIC_FILE_STORE` | `False` | Allow any user to create file store links |
| `MELCOW_NEW_USERS` | `True` | Send welcome message to new users |
| `MINIAPP_URL` | — | Public HTTPS URL of your bot's web server. Enables the Mini App and `/app` |
| `OMDB_API_KEY` | — | Free key from [omdbapi.com](https://www.omdbapi.com). Backup poster/info source |
| `IMDB_PROXY` | — | Optional proxy for imdbio |
| `TMDB_API_KEY` | — | Optional Mini App poster fallback |
| `AUTO_DELETE_TIME` | `600` | Seconds before sent files are deleted from the user's PM. `0` disables |
| `COLLECTION_NAME` | `Telegram_files` | MongoDB collection name for indexed files |
| `INDEX_REQ_CHANNEL` | `LOG_CHANNEL` | Channel where index requests are logged |

> Full list with defaults: [`info.py`](./info.py) · Example config: [`sample_info.py`](./sample_info.py)

---

## 🌐 Website

Your bot's web address (e.g. `https://yourapp.koyeb.app`) opens a movie website with a poster grid, search, quality/language filters, movie pages, light and dark themes, and mobile-friendly design.

- **Get a file:** Tap **Get on Telegram** → the bot opens and sends the file to your chat. Ban list, force-subscribe and auto-delete rules still apply. Nothing is downloaded directly from the website.
- **Safe by design:** The website never exposes Telegram file IDs. Each file gets a short token stored in MongoDB, deleted on every bot restart and automatically expires after 14 days. API requests are rate-limited per IP.
- **Series & filters:** Series files are grouped by season (S01, S02, etc.) in episode order. Quality and language filters are detected from filenames.
- **Short share links:** Share links like `/m/the-paradise-2026` for movies and `/s/money-heist` for series.
- **Poster previews:** Telegram and WhatsApp display proper previews with movie posters.
- **No extra setup:** Uses the same database and poster API keys (`OMDB_API_KEY`, optional `TMDB_API_KEY`).
- **Health check:** `/health` returns `ok` for uptime monitoring.

---

## 🎬 Telegram Mini App

A movie-poster browser that opens directly inside Telegram.

### Features

- Poster grid with search.
- Tap a poster to open its movie page.
- Full-size posters, ratings, genres and plots.
- Quality and language filters.
- Series season chips and grouped episodes.
- Select multiple files and send them to your PM.
- Auto-delete sent files after `AUTO_DELETE_TIME`.
- Duplicate movie filenames are merged into one card.
- Subtitle and audio files do not create separate movie cards.
- Re-indexed files are displayed only once.
- Poster lookup chain: imdbio → OMDb → optional TMDB.
- `/imdb` details with retries, caching and OMDb fallback.

### Setup

1. Deploy the bot and set `MINIAPP_URL=https://<your-app>.koyeb.app`.
2. Open [@BotFather](https://telegram.dog/BotFather).
3. Go to `/mybots` → your bot → **Bot Settings** → **Menu Button** → **Configure menu button**.
4. Set the URL to `https://<your-app>.koyeb.app/app` and choose a title such as `KuttuBot`.
5. Open your bot and tap **🎬 Open Mini App**, or send `/app`.

All Mini App API calls are verified using Telegram `initData` with HMAC-SHA256 and your bot token. Banned users and force-subscribe rules are respected.

---

## 🚀 Deployment

### ☁️ Koyeb (Recommended)

<a href="https://app.koyeb.com/deploy?type=git&repository=github.com/GouthamSER/KuttuBot&branch=main&name=kuttubot">
  <img src="https://www.koyeb.com/static/images/deploy/button.svg" alt="Deploy to Koyeb">
</a>

### ☁️ Scalingo

<a href="https://dashboard.scalingo.com/create/app?source=https://github.com/GouthamSER/KuttuBot">
  <img src="https://cdn.scalingo.com/deploy/button.svg" alt="Deploy to Scalingo">
</a>

### 🟣 Heroku

<details>
<summary>Click to expand</summary>
<br>
<a href="https://telegram.dog/XTZ_HerokuBot?start=QU0tUk9CT1RTL0V2YU1hcmlhIG1haW4">
  <img src="https://www.herokucdn.com/deploy/button.svg" alt="Deploy to Heroku">
</a>
</details>

### 🐳 Docker

<details>
<summary>Click to expand</summary>

```bash
git clone https://github.com/GouthamSER/KuttuBot
cd KuttuBot
# Set your variables in info.py or as environment variables
docker-compose up -d
```

`Dockerfile` and `docker-compose.yml` are included in the repository.
</details>

### 🖥️ VPS / Self-Host

<details>
<summary>Click to expand</summary>

```bash
# Requires Python 3.10+
git clone https://github.com/GouthamSER/KuttuBot
cd KuttuBot
pip3 install -U -r requirements.txt
cp sample_info.py info.py
# Edit info.py with your configuration
python3 bot.py
```
</details>

---

## 📋 Commands

### 👤 User Commands

| Command | Description |
|---|---|
| `/start` | Start the bot |
| `/help` | Get help information |
| `/about` | About the bot |
| `/id` | Get your Telegram ID |
| `/info` | Get information about a user |
| `/imdb` | Search for a movie on IMDb |
| `/app` | Open the Mini App (requires `MINIAPP_URL`) |

### 🔧 Filter & Connection Commands

| Command | Description |
|---|---|
| `/filter` | Add a manual filter |
| `/filters` | View all filters in this group |
| `/del` | Delete a specific filter |
| `/delall` | Delete all filters |
| `/connect` | Connect a group to your PM |
| `/disconnect` | Disconnect from the current group |
| `/connections` | List your active connections |
| `/settings` | Configure per-group settings |

### 🛡️ Admin Commands

| Command | Description |
|---|---|
| `/broadcast` | Broadcast a message to all users |
| `/index` | Index files from a channel |
| `/deleteall` | Delete all indexed files |
| `/delete` | Delete a specific indexed file |
| `/stats` | View database and file statistics |
| `/users` | List all users |
| `/chats` | List all chats |
| `/logs` | Get recent error logs |
| `/batch` | Create a shareable link for multiple posts |
| `/link` | Create a shareable link for a single post |
| `/ban` | Ban a user from the bot |
| `/unban` | Unban a user |
| `/leave` | Make the bot leave a chat |
| `/disable` | Disable the bot in a chat |
| `/enable` | Re-enable the bot in a chat |
| `/channel` | List all connected channels |

---

## 🗂️ Project Structure

```text
KuttuBot/
├── bot.py                  # Entry point & Bot class
├── info.py                 # All configuration variables
├── sample_info.py          # Config template (copy → info.py)
├── utils.py                # Shared async utilities
├── Script.py               # All message texts & templates
├── requirements.txt        # Python dependencies
├── Dockerfile              # Docker container config
├── docker-compose.yml      # Docker Compose config
├── plugins/
│   ├── pm_filter.py        # Auto filter, Language & Quality callbacks
│   ├── filters.py          # Manual filter management
│   ├── broadcast.py        # Broadcast system
│   ├── index.py            # Channel indexing
│   ├── inline.py           # Inline search
│   ├── connection.py       # PM ↔ group connection
│   ├── commands.py         # Start, help, file store & user commands
│   ├── channel.py          # Channel media handler
│   ├── miniapp.py          # Mini App API + initData authentication
│   ├── website.py          # Public website API + token links
│   ├── posters.py          # Filename parser + poster/info lookup
│   ├── webcode.py          # aiohttp web server routes
│   ├── misc.py             # ID, info, IMDb commands
│   ├── auto_approve.py     # Auto join request approval
│   ├── banned.py           # Banned user/chat middleware
│   ├── mov_ser_latest.py   # Latest movies & series listing
│   └── etc.py              # Extra/miscellaneous commands
├── miniapp/
│   └── index.html          # Mini App front-end
├── site/
│   └── index.html          # Public website front-end
└── database/
    ├── ia_filterdb.py      # Indexed file database with search cache
    ├── filters_mdb.py      # Manual filter database
    ├── users_chats_db.py   # Users and chats database
    └── connections_mdb.py  # PM–group connection database
```

---

## 🔄 Recent Improvements

- 🌐 **Public Website:** Movie website with poster grid, search, filters and Telegram file delivery through short-lived tokens.
- 🎬 **Telegram Mini App:** Poster grid → movie page → select files → send to PM.
- 🧩 **Duplicate Fix:** Movies merged into one card using IMDb IDs, with duplicate indexed files removed from display.
- 🖼️ **HD Posters:** imdbio first, OMDb backup, optional TMDB fallback.
- ☑️ **Select & Send All:** Select individual files or send all selected files to PM.
- ⏳ **Auto-Delete:** Sent files are removed after `AUTO_DELETE_TIME`, with a Delete Now button.
- 📝 **Full File Names:** No filename truncation in buttons or captions.
- ⚡ **Auto-Filter Speed:** Database settings and search results fetched in parallel using `asyncio.gather`.
- 🗑️ **Cleaned Filter Buttons:** Removed unnecessary Years, Seasons, Episodes and Send All filters; retained Language and Quality filters.
- 🧹 **Dead Code Removed:** Removed approximately 300 lines of unused handlers and data lists from `pm_filter.py`.
- 🔍 **Search Cache:** Repeated queries within 60 seconds return cached results.
- ⚡ **Broadcast Speed:** Removed the per-user two-second delay.
- 🔧 **FloodWait Fix:** Updated `e.x` to `e.value` for Pyrogram v2+ compatibility.
- 🌐 **Async HTTP:** Replaced blocking `requests` calls with `aiohttp`.
- 🐛 **Search Result Bug:** Fixed incorrect return type when regex matching fails.
- 📦 **Inline Search Fix:** Removed deprecated `pyrogram.emoji` import.

---

## 🙏 Credits

- [Pyrogram](https://github.com/pyrogram/pyrogram) by **Dan** — the MTProto library powering this bot.
- [EvaMaria](https://github.com/ritheshrkrm) by **Mahesh & Ritesh** — original bot base.
- [TroJanZ](https://github.com/trojanzhex) — [AutoFilterBot](https://github.com/trojanzhex/auto-filter-bot) base.
- [Goutham Josh](https://gouthamjosh.vercel.app) — repository maintainer, features and bug fixes.
- Everyone who starred, forked and contributed 💙

---

## ⚠️ Disclaimer & License

[![GNU AGPL v3](https://www.gnu.org/graphics/agplv3-155x51.png)](https://www.gnu.org/licenses/agpl-3.0.en.html)

Licensed under [GNU AGPL v3.0](./LICENSE).

> **Selling this code for money is strictly prohibited.**
>
> Forking for personal use is welcome. Please credit the original authors and do not rebrand the project as your own. Respect the community that built this. 🙏

---

<p align="center">
  Made with 💙 by <a href="https://github.com/GouthamSER">Goutham Josh</a>
  <br>
  <a href="https://github.com/GouthamSER/KuttuBot-Go">Explore KuttuBot-Go</a>
</p>
