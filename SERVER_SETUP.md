# Setting up VoxHumana on a server

This guide is for anyone who wants to host their own copy of VoxHumana, such as for a lab, class, or
department. It covers a fresh Linux server, from installation to a public web address.

You may not need it:

- **To use VoxHumana,** go to [stanley.byu.edu/VoxHumana](https://stanley.byu.edu/VoxHumana/). There's
  nothing to install.
- **To run it on your own computer,** follow "Running locally" in the [README](README.md). It's a much
  shorter process.

You'll need to be comfortable with the Linux command line and have administrator (`sudo`) access. If
that isn't you, this is the document to send to your IT department.

**Contents**

1. [What you need](#1-what-you-need)
2. [Prepare the server](#2-prepare-the-server)
3. [Install VoxHumana](#3-install-voxhumana)
4. [Install the Montreal Forced Aligner](#4-install-the-montreal-forced-aligner)
5. [Install FAVE-extract (optional)](#5-install-fave-extract-optional)
6. [Download the Whisper models](#6-download-the-whisper-models)
7. [Test it](#7-test-it)
8. [Keep it running](#8-keep-it-running)
9. [Give it a web address](#9-give-it-a-web-address)
10. [Before you share it](#10-before-you-share-it)
11. [Updating](#11-updating)
12. [Files, logs, and disk space](#12-files-logs-and-disk-space)
13. [Settings](#13-settings)
14. [Troubleshooting](#14-troubleshooting)

The examples use these names. Replace them with your own.

| In the examples | What it is |
|---|---|
| `voxhumana` | The Linux account that runs VoxHumana |
| `/srv/VoxHumana` | The folder it's installed in |
| `voxhumana.example.edu` | Your web address |

---

## 1. What you need

- **Operating system:** Ubuntu 22.04 or later. Other Linux distributions should work with their own
  package commands.
- **Processor:** at least 3 cores, so that VoxHumana can transcribe one recording while it aligns
  another. With fewer, it does one job at a time.
- **Memory:** 16 GB. Whisper's developers list about 2 GB for the Small model, 5 GB for Medium, 6 GB for
  Turbo, and 10 GB for Large.
- **Disk space:** at least 50 GB. A job can use 2–4 GB while it runs. VoxHumana turns away new jobs when
  less than 5 GB is free.
- **Graphics card (optional):** Whisper is much faster with an NVIDIA GPU, and uses one automatically if
  NVIDIA's driver is installed.

For comparison, VoxHumana's own server has 6 cores, 16 GB of memory, and no GPU. A one-hour recording takes
it roughly 40 minutes for all three steps with the Small model.

## 2. Prepare the server

Run these as an administrator.

```bash
sudo apt update
sudo apt install -y git curl ffmpeg build-essential praat
```

VoxHumana always needs Praat, which it uses to build transcripts and TextGrids. Check which version you got:

```bash
praat --version
```

VoxHumana's own server uses 6.4.49. If yours is much older, download the "barren" (command-line) build from
[Praat's website](https://www.fon.hum.uva.nl/praat/download_linux.html) and put the `praat` file in
`/usr/local/bin/`.

Next, create an account to run VoxHumana, and a folder that it owns:

```bash
sudo useradd --create-home --shell /bin/bash voxhumana
sudo mkdir -p /srv/VoxHumana
sudo chown voxhumana:voxhumana /srv/VoxHumana
```

**Do steps 3–7 as that account.** MFA and Whisper keep their models in the home folder of whoever installs
them, so if you install them as yourself, VoxHumana won't find them. To switch to the account:

```bash
sudo -iu voxhumana
```

## 3. Install VoxHumana

Install [uv](https://docs.astral.sh/uv/), which gets the right version of Python and all of VoxHumana's
Python packages:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.local/bin/env
```

Then download VoxHumana:

```bash
git clone https://github.com/JoeyStanley/VoxHumana.git /srv/VoxHumana
cd /srv/VoxHumana
uv sync
```

To check it (this should end with `OK`):

```bash
uv run python -c "import whisper, new_fave, tgt, librosa, fastapi; print('OK')"
```

## 4. Install the Montreal Forced Aligner

MFA needs its own conda environment, because its packages conflict with VoxHumana's. If the account
doesn't have conda, install Miniforge, which MFA's developers recommend:

```bash
curl -L -o ~/miniforge.sh "https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-$(uname -m).sh"
bash ~/miniforge.sh -b -p ~/miniforge3
~/miniforge3/bin/conda init bash
source ~/.bashrc
```

Create the environment, which has to be named `aligner`, and download the models:

```bash
conda create -n aligner -c conda-forge montreal-forced-aligner=3.4.5 -y
cd /srv/VoxHumana
bash scripts/setup_mfa_models.sh
```

The script downloads the acoustic models, dictionaries, and G2P models for every language that VoxHumana
supports. It's safe to run again, since it skips anything it already has.

### Offering more than one version of MFA

VoxHumana lists every version of MFA it finds in an environment named `aligner` or `aligner-<something>`. To
add 3.3.9, for example:

```bash
conda create -n aligner-3.3.9 -c conda-forge montreal-forced-aligner=3.3.9 -y
```

It appears in the form the next time someone loads the page. The versions share the same models, so
there's nothing else to download. Avoid 3.3.5 through 3.4.2, which have
[a bug](https://github.com/MontrealCorpusTools/Montreal-Forced-Aligner/issues/974) that skips part of the
alignment. The default version is `PREFERRED_MFA_VERSION` in `pipeline/mfa_versions.py`.

## 5. Install FAVE-extract (optional)

FAVE-extract is an older, English-only way to measure formants, for comparing with FAVE or DARLA results.
Everything else works without it.

```bash
cd /srv/VoxHumana
bash scripts/setup_fave_extract.sh
```

The script puts FAVE-extract in its own folder, `.venv-fave`, because it needs Python 3.10 and older
packages.

## 6. Download the Whisper models

Whisper downloads a model the first time someone uses it. To keep your first users from waiting for that,
download all four now (about 6.5 GB):

```bash
cd /srv/VoxHumana
for m in small turbo medium large; do
  uv run python -c "import whisper; whisper.load_model('$m')"
done
```

## 7. Test it

Copy a short recording to the server, somewhere the `voxhumana` account can read it, and run all three
steps on it:

```bash
cd /srv/VoxHumana
uv run python main.py /path/to/recording.wav data/setup_test
```

You should end up with a transcript in `data/setup_test/whisper_output`, a TextGrid in
`data/setup_test/mfa_output`, and spreadsheets in `data/setup_test/newfave_output`. You can delete
`data/setup_test` afterward.

That's the last step for the `voxhumana` account. Type `exit` to go back to your own.

## 8. Keep it running

As an administrator, create `/etc/systemd/system/voxhumana.service`:

```ini
[Unit]
Description=VoxHumana web server
After=network.target

[Service]
Type=simple
User=voxhumana
WorkingDirectory=/srv/VoxHumana
# Lets VoxHumana find conda (for MFA), Praat, and ffmpeg.
Environment="PATH=/home/voxhumana/miniforge3/condabin:/usr/local/bin:/usr/bin:/bin"
ExecStart=/srv/VoxHumana/.venv/bin/uvicorn web.app:app --host 127.0.0.1 --port 8000 --workers 1
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Keep `--workers 1`. VoxHumana keeps its list of jobs in memory, so a second worker wouldn't know about the
first one's jobs.

Then start it:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now voxhumana
sudo systemctl status voxhumana
```

The `.service`, `.timer`, and deploy files in `scripts/` belong to VoxHumana's own server. They have its
folders and account in them, and they update the site whenever the code on GitHub changes. You don't need
them.

## 9. Give it a web address

VoxHumana only accepts connections from the server itself. A web server such as nginx passes visitors
along to it and handles HTTPS.

```bash
sudo apt install -y nginx certbot python3-certbot-nginx
```

Create `/etc/nginx/sites-available/voxhumana`:

```nginx
server {
    listen 80;
    server_name voxhumana.example.edu;

    # VoxHumana accepts recordings up to 1 GB. nginx's own limit is 1 MB.
    client_max_body_size 1100M;

    # Leave time for large uploads on slow connections.
    client_body_timeout 300s;
    proxy_read_timeout 300s;
    proxy_send_timeout 300s;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

Turn it on:

```bash
sudo ln -s /etc/nginx/sites-available/voxhumana /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

Then add HTTPS, which matters because people will be uploading recordings of their participants. This sets
up a free certificate that renews itself. If your institution issues its own certificates, use one of those
instead.

```bash
sudo certbot --nginx -d voxhumana.example.edu
```

### If VoxHumana shares an address with another site

To put it at an address like `www.example.edu/VoxHumana/`, two things have to change together.

1. In the existing site's nginx settings, add this inside its `server` block, along with the upload limit and
   timeouts from above. The slash at the end of the `proxy_pass` line is required.

   ```nginx
   location /VoxHumana/ {
       proxy_pass http://127.0.0.1:8000/;
       proxy_set_header Host $host;
       proxy_set_header X-Real-IP $remote_addr;
       proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
   }
   ```

2. In `voxhumana.service`, add this line under `[Service]`, then run `sudo systemctl daemon-reload` and
   `sudo systemctl restart voxhumana`:

   ```ini
   Environment="VXH_ROOT_PATH=/VoxHumana"
   ```

If you skip the second one, the page loads but nothing on it works. To check, run these with your own
address:

```bash
# Should print: const ROOT_PATH = "/VoxHumana";
curl -s https://www.example.edu/VoxHumana/ | grep -o 'const ROOT_PATH = "[^"]*";'

# Should print 200
curl -s -o /dev/null -w "%{http_code}\n" https://www.example.edu/VoxHumana/content/about.md

# Should print 422 (it got through, but there was no recording)
curl -s -o /dev/null -w "%{http_code}\n" -X POST https://www.example.edu/VoxHumana/api/jobs
```

With a different web server, such as Apache, you need the same things: remove `/VoxHumana` from the address
before passing requests along, allow uploads of at least 1.1 GB, and allow a few minutes for them.

## 10. Before you share it

**Change the text that describes the original site.** The pages say that recordings are processed on BYU's
server, and they give Joey Stanley's email address for help and class codes. This lists the lines to look at:

```bash
cd /srv/VoxHumana
grep -rn "BYU\|voxhumana.ling@gmail.com" web --include="*.md" --include="*.html" --include="*.py"
```

**Check that the privacy answer is true for your server.** People may use it for an IRB protocol. It's under
"Is my data stored on the server?" in `web/static/content/faq.md`, and
[Files, logs, and disk space](#12-files-logs-and-disk-space) has the details of what's kept.

**Save the password for the admin page.** The page is at `/admin`, where you can see the queue and make class
codes. VoxHumana creates the password the first time it starts:

```bash
sudo cat /srv/VoxHumana/data/admin_token.txt
```

To change the password, delete that file and restart VoxHumana.

**Submit a job through the website,** to be sure that everything works together.

## 11. Updating

Restarting stops any jobs that are running or waiting, so look at the queue on the admin page first.

1. Read what's new in the [changelog](CHANGELOG.md). It says so if an update needs anything extra, such as a
   new model.
2. As the `voxhumana` account, get the new version. This keeps the changes you made to the text.

   ```bash
   cd /srv/VoxHumana
   git pull --rebase --autostash origin main
   uv sync
   ```

3. If the changelog mentions a new language, run `bash scripts/setup_mfa_models.sh` again.
4. As an administrator, restart it:

   ```bash
   sudo systemctl restart voxhumana
   ```

## 12. Files, logs, and disk space

Everything that people submit, and everything VoxHumana makes from it, is in `/srv/VoxHumana/data`. It cleans
up after itself.

| What | Where | How long it's kept |
|---|---|---|
| Recordings and working files | `data/jobs/` | Deleted when the job ends, even if it fails |
| Results | `data/jobs/` | 72 hours after the job ends |
| A log for each job | `data/logs/YYYY-MM/` | Until you delete it |
| One line per job, for usage statistics | `data/logs/summary.jsonl` | Until you delete it |
| Class codes | `data/class_codes.json` | Until you delete it |

If the server crashes during a job, the leftover recording is deleted once VoxHumana is running again.

**The logs contain personal information.** They have no audio or transcripts, but both kinds record the
submitter's IP address and browser. Each job's log also has the name of the recording, which may identify a
participant, along with any transcription hints and the full error message if the job failed. Decide how long
your institution should keep them.

When someone reports a problem, ask for their job ID, and look for the log with that name.

## 13. Settings

These are optional. Add them to `voxhumana.service` as `Environment=` lines, like the `PATH` one, then run
`sudo systemctl daemon-reload` and restart VoxHumana.

| Setting | What it does |
|---|---|
| `VXH_ROOT_PATH` | The path VoxHumana is under, if it [shares an address](#if-voxhumana-shares-an-address-with-another-site) |
| `VXH_CPU_CORES` | How many processor cores to use. The default is all of them. |
| `VXH_PIPELINE` | `0` does one job at a time, which uses less memory. `1` lets one job be transcribed while another is aligned. The default is `1` with 3 or more cores. |
| `VXH_PRAAT_PATH` | Where Praat is, if it isn't on the `PATH`. FAVE-extract ignores this and needs `praat` on the `PATH`. |

The upload limit (`MAX_UPLOAD_BYTES`) and how long results are kept (`JOB_RETENTION_HOURS`) are near the top
of `web/app.py`. If you change them, change what the pages say about them too, and nginx's upload limit.

## 14. Troubleshooting

To see what VoxHumana has been printing, including why it won't start:

```bash
sudo journalctl -u voxhumana -n 100
```

| Problem | Likely cause |
|---|---|
| Alignment fails right away, or the form doesn't list the right MFA versions | VoxHumana can't find conda. Check the `PATH` line in `voxhumana.service`, and that the `voxhumana` account is the one that installed MFA. |
| "Could not find the Praat executable" | Praat isn't installed, or isn't on that same `PATH`. |
| The page loads, but the menu says "Could not load content" and jobs fail immediately | `VXH_ROOT_PATH` is missing or doesn't match the address. |
| Large uploads fail, but small ones work | The upload limit or timeouts in nginx, or in another server in front of it. |

If you get stuck or find a mistake in this guide, email
[voxhumana.ling@gmail.com](mailto:voxhumana.ling@gmail.com).
