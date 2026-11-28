# WebUI: Getting Started

The WebUI is a website where you control LingosBot. You sign in, save your Lingos login, pick how many lessons to do, and press a button. It can also run lessons on a schedule, collect your vocabulary into a library and send results to Telegram. Each person gets a private workspace that other users cannot see.

![Dashboard](../assets/screenshots/webui-dashboard.png)

## Part A: I got an account / want to sign up

### 1. Sign in

1. Open the address your administrator gave you (for example <http://127.0.0.1:8080>).
2. Type your **email** and **password**, then press **Sign in**.
3. To change your password later, open **Account → Workspace password**.

### 2. No account yet? Sign up

What you can do on the sign-in page depends on how the administrator set it up:

| Mode | What you see | What happens |
|------|--------------|--------------|
| Admin-created accounts (default) | "Accounts are created by your administrator." | You cannot sign up yourself. Ask the administrator for an account. |
| Approval required | **Create an account** link, then **Request access** | You send a request. You can sign in only **after an administrator approves it**. |
| Open registration | **Create an account** link, then **Create account** | Your account works right away. |

1. On the sign-in page, click **Create an account** (or open `/#register`).
2. Enter your email and a password of **at least 12 characters**, twice.
3. Press **Request access** or **Create account**.

### 3. Save your Lingos login

Your workspace password and your Lingos password are two different things.

1. Open **Account → Lingos credentials**.
2. Enter your **Lingos email** (not a username) and **Lingos password**.
3. Press **Save credentials**.
4. Press **Verify credentials** to check that the login works. This also loads your classes. No lessons are started. Your Lingos password is stored encrypted and is never shown again.

### 4. Choose lessons and classes

1. Open **Config → Lesson defaults**.
2. Set **Default lessons per class** (how many lessons per class each run does).
3. Under **Lessons per class**, press **Sync classes** to load your classes. For each class you can type a number, leave it blank to use the default, or type **0** to skip that class.
4. Press **Save config**.

### 5. Start a run and watch it

1. Open **Dashboard**.
2. Check **Lessons per class** and press **Run now**. This number applies only to this run.
3. Watch progress under **Lesson activity**. You can close the tab; the run keeps going. Come back later to see it.
4. To stop, press **Stop run**. Lessons that are already finished stay finished.
5. **Last lesson run** shows the result of your latest run.

### 6. Your vocabulary library

1. Open **Library** and press **Collect all words**. This gathers the words from all your classes without doing any lessons.
2. Use **Find a wordset** to search.
3. Tick the wordsets you want (up to 500), or use **Select all shown**.
4. Press **Download MD** for a Markdown file or **JSON** for a JSON file. You get one combined file.
5. To download everything, open **Download entire library** and choose **Markdown** or **JSON**.

![Library](../assets/screenshots/webui-library.png)

### 7. Set a schedule

1. Open **Config → Schedule** (or **Edit schedule** on the Dashboard).
2. Turn on **Run automatically**.
3. Pick a **Start time**, a **Timezone** (for example `Europe/Warsaw`) and the days under **Repeat on**.
4. Press **Save schedule**.
5. Need to skip one day? On the Dashboard, press **Skip next run**. Later runs stay on. The server has to be running at the scheduled time.

![Schedule](../assets/screenshots/webui-schedule.png)

### 8. Telegram notifications (optional)

This works only if the administrator has turned on the Telegram bot.

1. Open **Account → Telegram** and press **Create link code**.
2. Press **Open Telegram**, then press **Start** in the bot chat. (Or copy the code and send it to the bot.)
3. Back in the WebUI, turn on **Lesson run notifications**. They are off until you do this.

Administrators can also turn on **Registration request notifications** in **Account → Telegram**. Each administrator opts in separately. New requests in **Approval required** mode send a private alert without the applicant's email; review the request under **Users → Registration requests**.
4. To stop, press **Disconnect**, or send `/stop` to the bot.

You only get a short result after lesson runs finish. The bot cannot start or stop lessons.

![Telegram](../assets/screenshots/webui-telegram.png)

### 9. Light or dark theme

Click the moon/sun button in the top corner. The page follows your device setting until you pick a theme yourself. Your choice is saved in this browser only.

![Dark theme](../assets/screenshots/webui-dark.png)

## Part B: I want to host it

The easiest way is [Docker Compose](https://docs.docker.com/get-docker/) (v2.24.4 or later) and a copy of this repository. GitHub Actions publishes ready-to-run `linux/amd64` and `linux/arm64` images in [GitHub Packages](https://github.com/blestafist/LingosBot/pkgs/container/lingosbot-webui). Use a specific version; there is no `latest` image tag.

1. Generate an encryption key **once**:

   ```sh
   openssl rand -base64 32
   ```

2. Create the file `docker-webui/.env` (never commit it):

   ```sh
   ADMIN_USER=admin@example.com
   ADMIN_PASSWORD=choose-a-long-unique-password
   ENCRYPTION_KEY=paste-the-key-from-step-1
   COOKIE_SECURE=0
   RELEASE_VERSION=v2.2.3
   ```

   Use `COOKIE_SECURE=0` only when you open the site at `http://127.0.0.1`. Behind HTTPS, use `1`.

3. From the repository root, download and start it:

   ```sh
   cd docker-webui
   docker compose -f docker-compose.yml -f docker-compose.registry.yml pull webui
   docker compose -f docker-compose.yml -f docker-compose.registry.yml up -d --no-build --pull never webui
   ```

4. Open <http://127.0.0.1:8080> and sign in with `ADMIN_USER` and `ADMIN_PASSWORD`.
5. Create accounts in **Users**, or choose a mode under **Users → Workspace registration**. With **Approval required**, new requests appear on the administrator's Dashboard and in **Users → Registration requests**.

> [!WARNING]
> Generate `ENCRYPTION_KEY` **once** and keep it somewhere safe. Use the same key after every update and restart. If you lose it or change it, every saved Lingos password becomes unreadable and all users must enter them again.

### Update or roll back a running server

1. Work in the **existing** Compose project directory. Keep its project name, `.env`, encryption key, port mapping and `/data` volume. If migrating from a local image, add `docker-compose.registry.yml` alongside your existing `docker-compose.yml` without overwriting local settings. Include any other overrides you normally use in the commands below. Keep the currently running image for rollback.
2. Back up SQLite with an online backup (`sqlite3 .backup` or another SQLite backup tool) and back up `.env` and the Compose files privately. Do not copy the live database file on its own; it uses WAL. Check that the backup opens and passes `PRAGMA quick_check`.
3. Pull the new image before stopping anything. If the package is private, use `docker login ghcr.io` with a GitHub account that has package access and a personal access token (classic) with `read:packages`. Use `--password-stdin`; don't put the token in `.env`.

   ```sh
   RELEASE_VERSION=v2.2.3 docker compose -f docker-compose.yml -f docker-compose.registry.yml pull webui
   ```

4. Wait for the active task to finish and choose a time without imminent scheduled runs. Avoid starting new tasks while switching. Set `RELEASE_VERSION=v2.2.3` in `.env`, then recreate only WebUI:

   ```sh
   docker compose -f docker-compose.yml -f docker-compose.registry.yml up -d --no-deps --no-build --pull never webui
   docker compose -f docker-compose.yml -f docker-compose.registry.yml ps webui
   curl --fail --silent --show-error -o /dev/null http://127.0.0.1:8080/
   ```

   Use your actual local port in `curl`. Check the account list and **Worker version** on the admin Dashboard. A single instance will be briefly unavailable during the switch.
5. If checks fail, restore the previous `RELEASE_VERSION` and run the same `up` command with the previous image already downloaded. If migrating from a local build, use the original Compose files and local image instead. Do not run `down -v`. Restore SQLite from backup only if required and with WebUI stopped; that discards changes made after the backup.

The original `docker compose -f docker-webui/docker-compose.yml up -d --build` remains available for building from **published GitHub Release** assets instead of using Packages.

### Enable admin telemetry

Admin telemetry and lesson management are off by default. Set `ADMIN_TELEMETRY=1` in `docker-webui/.env` and recreate WebUI with the same Compose files you use for updates. For custom Compose files, pass `ADMIN_TELEMETRY` through the service's `environment:` section as well. This also lets administrators edit a member's saved lesson config and explicitly start a run for them. To hide both panels and block their APIs again, set it to `0` and recreate. There is no switch in WebUI; the old instance setting does not carry over.

## Common problems

- **"Sign-in failed."** Check the email and password. If you just requested an account, an administrator must approve it first.
- **No "Create an account" link.** Registration is set to admin-created accounts. Ask the administrator.
- **Signing in shows `{"error":"forbidden"}` or you are not kept signed in.** `COOKIE_SECURE=1` (the Compose default) is set while you use plain `http://`. Set `COOKIE_SECURE=0` for local HTTP, or use HTTPS.
- **The server will not start: "ENCRYPTION_KEY must be base64 for exactly 32 bytes".** Generate it with `openssl rand -base64 32` and paste it whole.
- **Telegram says "Not enabled".** The administrator has not set `TELEGRAM_BOT_TOKEN`.
- **A run says "interrupted".** The server restarted during the run. Check Lingos before you run again.
- **A scheduled run did not happen.** The server must be on at that time. After downtime, one missed run starts as soon as possible.

---

Running without Docker, every environment variable, security model and tests → [Technical reference](reference.md)
