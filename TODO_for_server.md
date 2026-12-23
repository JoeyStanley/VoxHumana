# VoxHumana — Server Deployment Checklist

This document covers everything needed to get VoxHumana running on a fresh server.
Work through the sections in order. Steps marked [ONE-TIME] only need to be done
once when first setting up the server; everything else applies to each new deployment.

---

## 1. Server requirements [ONE-TIME]

**OS:** Ubuntu 22.04 LTS or later (other Linux distros work; macOS works for local testing)

**Minimum hardware:**
- 8 GB RAM (Whisper turbo model needs ~4 GB; leave headroom for MFA + OS)
- 4 CPU cores (MFA uses 1 job by default; more cores help if num_jobs is raised)
- 50 GB disk minimum; 200 GB recommended (each job can use 2–4 GB temporarily)

**GPU (optional but recommended):**
- Whisper will automatically use CUDA if available, reducing transcription time from
  ~1× real-time to ~0.1× real-time
- Requires NVIDIA GPU, CUDA toolkit, and a torch installation with GPU support
- Without a GPU, a 1-hour interview takes roughly 60 minutes to transcribe

**Required system packages:**
```bash
sudo apt update && sudo apt install -y git ffmpeg build-essential
```
ffmpeg is required by both Whisper (audio decoding) and librosa (duration detection).

---

## 2. Python environment [ONE-TIME]

VoxHumana uses `uv` for dependency management. Install it and sync the project:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.cargo/env   # or open a new shell

git clone https://github.com/JoeyStanley/VoxHumana.git
cd VoxHumana
uv sync
```

To verify the install:
```bash
uv run python -c "import whisper, new_fave, tgt, librosa, fastapi; print('OK')"
```

---

## 3. MFA conda environment [ONE-TIME]

MFA must run in its own conda environment (it has dependency conflicts with the
main project). Install Miniconda if not already present:

```bash
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh -b -p $HOME/miniconda3
source $HOME/miniconda3/etc/profile.d/conda.sh
echo 'source $HOME/miniconda3/etc/profile.d/conda.sh' >> ~/.bashrc
```

Create the aligner environment:

```bash
conda create -n aligner -c conda-forge montreal-forced-aligner=3.4.5 -y
```

### Adding another version of MFA

VoxHumana offers every version of MFA it finds in a conda environment named `aligner` or
`aligner-<something>`. Create the environment as the account that runs VoxHumana (`shiny`). To add
3.4.5 to a server whose `aligner` environment has 3.3.9:

```bash
conda create -n aligner-3.4.5 -c conda-forge montreal-forced-aligner=3.4.5 -y
```

It shows up the next time someone loads the page, with no restart or new models needed (versions
share the models in `~/Documents/MFA`). The default is `PREFERRED_MFA_VERSION` in
`pipeline/mfa_versions.py`, or the newest version installed if that one isn't. Don't remove or
upgrade the environment with 3.3.9: people need it to match results from before 3.4.5.

### Recommended: run the setup script

`scripts/setup_mfa_models.sh` downloads every pretrained model VoxHumana needs —
acoustic + dictionary models for all 5 supported languages, plus G2P models for the
languages that have one (used by "Let MFA guess" out-of-vocabulary handling, see
`pipeline/align_with_mfa.py`) — and is **safe to re-run anytime**: `mfa model download`
itself checks its local cache and skips anything already present, so running it again
(e.g. on a later deploy, or just to double check) takes a few seconds and changes
nothing. There's no need to set up any kind of startup hook or disable it after first
use — just run it once now, and re-run it again by hand whenever `pipeline/languages.py`
gains a new language or G2P entry.

```bash
bash scripts/setup_mfa_models.sh
```

### Manual steps (what the script does, if you'd rather run it by hand)

```bash
conda run -n aligner mfa model download acoustic english_us_arpa
conda run -n aligner mfa model download dictionary english_us_arpa
conda run -n aligner mfa model download g2p english_us_arpa

for m in spanish_mfa french_mfa german_mfa portuguese_mfa; do
  conda run -n aligner mfa model download acoustic $m
  conda run -n aligner mfa model download dictionary $m
done
for m in french_mfa german_mfa; do
  conda run -n aligner mfa model download g2p $m
done
```
(`spanish_mfa`/`portuguese_mfa` have no G2P model in MFA's catalog under those exact
names — see the comment above `MFA_G2P_MODEL_BY_DICTIONARY` in `pipeline/languages.py`.)

Models are stored in `~/Documents/MFA/pretrained_models/` (MFA's global model store).
This is expected — models are shared across all jobs on the server and are never
duplicated. Per-job working data is isolated via `--temporary_directory` in the code.

To verify:
```bash
conda run -n aligner mfa version
conda run -n aligner mfa model list acoustic
conda run -n aligner mfa model list dictionary
conda run -n aligner mfa model list g2p
```

---

## 3a. FAVE-extract environment (optional, legacy formant extraction) [ONE-TIME]

FAVE-extract (https://github.com/JoFrhwld/FAVE) is a legacy, English-only vowel-formant
extractor kept alongside new-fave for users who want output comparable to the original
FAVE/DARLA algorithm. It's optional — new-fave remains the default and only new-fave is
required for the app to run. Skip this section if FAVE-extract support isn't needed yet.

It needs its own venv, separate from both the main project venv and MFA's conda env: it
pins `numpy <2.0`, which can't coexist with the `numpy >=2.0` that new-fave/librosa/
openai-whisper resolve to under this project's Python >=3.13 requirement. Unlike MFA it
has no compiled/non-Python dependency, so a plain venv is enough — no conda needed.

It also needs **Python 3.10, not 3.11+**: FAVE-extract still opens some files with the
Python 2-era `'rU'` mode, which was removed entirely in Python 3.11. And it needs
**`setuptools<81`** pinned alongside it: it uses the now-deprecated `pkg_resources` API to
locate its bundled Praat scripts, and setuptools 81+ dropped that API.

FAVE-extract also requires a `praat` (or `praatcon`) binary — a separate, non-Python
dependency, distinct from the venv above.

### Recommended: run the setup script

`scripts/setup_fave_extract.sh` does all of the above in one step and is safe to re-run
(each part is skipped if already done):

```bash
bash scripts/setup_fave_extract.sh
```

It creates `.venv-fave` (Python 3.10, FAVE-extract, pinned `setuptools`), downloads
Praat's headless "barren" Linux build for the server's architecture, and symlinks it into
`/usr/local/bin/praat` — the one step that needs `sudo`, so the systemd-run app can find
it on `PATH` too, not just an interactive login shell. Nothing else on the server is
touched. On macOS (local dev), it skips the Praat download and just sets up the venv —
install Praat normally there (https://www.praat.org) and either put its binary on `PATH`
or pass `config["praat_path"]` explicitly (see `pipeline/extract_with_fave.py`) — e.g.
`/Applications/Praat.app/Contents/MacOS/praat`.

### Manual steps (what the script does, if you'd rather run it by hand)

```bash
cd /path/to/VoxHumana
uv venv --python 3.10 .venv-fave
uv pip install --python .venv-fave/bin/python \
    "git+https://github.com/JoFrhwld/FAVE@v2.0.3" "setuptools<81"
```

(`v2.0.3` is the latest tagged commit on GitHub as of this writing but hasn't been
published to PyPI yet, which only has `fave==2.0.2`; the git tag is used here to get any
fixes since then. Re-check for a newer release before deploying.)

Download Praat's Linux command-line ("barren") build from
https://www.fon.hum.uva.nl/praat/download_linux.html, extract it somewhere (e.g.
`~/praat-bin/`), and symlink it onto `PATH` so both your shell and the systemd service can
find it:
```bash
sudo ln -sf ~/praat-bin/praat /usr/local/bin/praat
```

To verify the whole setup:
```bash
.venv-fave/bin/python -c "import fave; import importlib.metadata; print(importlib.metadata.version('fave'))"
praat --version
```

---

## 4. Whisper model pre-download [ONE-TIME]

Whisper downloads its model on first use to `~/.cache/whisper/`. Pre-download it
so the first real user doesn't wait an extra few minutes:

```bash
uv run python -c "import whisper; whisper.load_model('small'); print('Whisper model ready')"
```

`small` is the web default (~460 MB). Other models users may select (turbo, medium, large)
should also be pre-downloaded if you expect them to be used:
```bash
uv run python -c "import whisper; [whisper.load_model(m) for m in ['turbo','medium','large']]"
```
(`large` is ~3 GB — the biggest of the four.)

---

## 5. Directory setup

`data/jobs/` and `data/logs/` are both created automatically by the app on
startup, but verify the server user has write permissions:

```bash
mkdir -p data/jobs data/logs
chmod 755 data/jobs data/logs
```

**Admin token.** On first startup the app creates `data/admin_token.txt` (mode 600),
the password for the `/admin` page (class codes and the queue view). It's generated
on the server so nothing secret goes into the public repo. Read it once over SSH:
```bash
cat data/admin_token.txt
```
To change it, delete the file and restart the service. A new one is generated.
Class codes are saved in `data/class_codes.json`, so they survive restarts.

If running as a dedicated service user (recommended), ensure that user owns the
entire VoxHumana directory:
```bash
sudo chown -R vxhuser:vxhuser /path/to/VoxHumana
```

---

## 6. Running the server

**Development / testing:**
```bash
uv run uvicorn web.app:app --host 0.0.0.0 --port 8000 --reload
```

**Production (no auto-reload, single worker required):**
```bash
uv run uvicorn web.app:app --host 127.0.0.1 --port 8000 --workers 1
```

IMPORTANT: Always use `--workers 1`. The pipeline uses an in-memory job store and
in-process job queues — multiple workers would have separate job stores and
break job status polling.

**Queue setup (optional environment variables).** With 3 or more CPU cores, VoxHumana
runs two queues at once (Whisper in one, MFA + formant extraction in the other) and
shares cores between them. With fewer, it falls back to a single queue. To override:
- `VXH_PIPELINE=0` forces the single queue (e.g. if memory gets tight); `VXH_PIPELINE=1`
  forces two queues.
- `VXH_CPU_CORES=N` sets how many cores VoxHumana treats as its own (default: all of them).
Set these the same way as `VXH_ROOT_PATH` (an `Environment=` line in the systemd unit).
The admin page shows which setup is active.

**If VoxHumana is deployed under a sub-path** (e.g. `https://your-domain.byu.edu/VoxHumana/`
instead of owning the whole domain), you MUST also set `VXH_ROOT_PATH` in the
environment before starting uvicorn:

```bash
export VXH_ROOT_PATH=/VoxHumana
uv run uvicorn web.app:app --host 127.0.0.1 --port 8000 --workers 1
```

The frontend bakes this path into every API/content URL it fetches. If it's left
unset on a sub-path deployment, the app *looks* like it's running (the page loads,
`/api/jobs` responds to direct requests) but every in-browser action silently
breaks: the About/Guide/Cite/FAQ tabs show "Could not load content", and
submitting a job fails immediately with no Job ID and a garbled error like "The
string did not match the expected pattern" (the browser trying to parse an HTML
404 page as JSON). This is easy to get wrong because nothing in local dev or a
root-domain deployment exercises this path — see the verification step in
§11 to catch it before handing the URL to users.

---

## 7. Systemd service (keep server running) [ONE-TIME]

Create `/etc/systemd/system/voxhumana.service`:

```ini
[Unit]
Description=VoxHumana web server
After=network.target

[Service]
Type=simple
User=vxhuser
WorkingDirectory=/path/to/VoxHumana
# Only needed for a sub-path deployment (see §6) — omit entirely for a
# dedicated domain deployed at the root.
Environment=VXH_ROOT_PATH=/VoxHumana
ExecStart=/path/to/VoxHumana/.venv/bin/uvicorn web.app:app --host 127.0.0.1 --port 8000 --workers 1
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Then enable and start it:
```bash
sudo systemctl daemon-reload
sudo systemctl enable voxhumana
sudo systemctl start voxhumana
sudo systemctl status voxhumana
```

To view logs:
```bash
sudo journalctl -u voxhumana -f
```

---

## 8. Nginx reverse proxy [ONE-TIME]

Nginx sits in front of uvicorn, handles HTTPS, and must be configured to accept
large uploads (default nginx limit is 1 MB — VoxHumana allows up to 1 GB).

Install nginx:
```bash
sudo apt install -y nginx
```

Create `/etc/nginx/sites-available/voxhumana`:
```nginx
server {
    listen 80;
    server_name your-domain.byu.edu;

    # Must match or exceed MAX_UPLOAD_BYTES in web/app.py
    client_max_body_size 1G;

    # Increase timeouts for long-running uploads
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

Enable it:
```bash
sudo ln -s /etc/nginx/sites-available/voxhumana /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 8a. Sub-path deployment (app doesn't own the whole domain)

If VoxHumana is being added under an existing site — e.g. `your-domain.byu.edu/VoxHumana/`
rather than a dedicated `your-domain.byu.edu` — the config above needs two changes
working together, or the app will half-work: the page loads, but every button
silently fails (see §6 for exactly what that looks like).

1. **The reverse proxy must route the sub-path and strip the prefix** before
   forwarding to uvicorn, since the Python app itself doesn't know about the
   prefix and serves everything from its own root:
   ```nginx
   location /VoxHumana/ {
       proxy_pass http://127.0.0.1:8000/;   # trailing slash strips /VoxHumana/
       proxy_set_header Host $host;
       proxy_set_header X-Real-IP $remote_addr;
       proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
   }
   ```
2. **`VXH_ROOT_PATH=/VoxHumana` must be set** in the environment that starts
   uvicorn (see §6/§7), so the HTML the app serves points back at
   `/VoxHumana/...` instead of `/...`. Skipping this is the mistake to watch
   for — the proxy alone isn't enough.

If the existing site isn't served by nginx at all (Apache, IIS, or a university
CMS gateway are all common on BYU infrastructure), the same two requirements
still apply — whoever owns that front-end config needs the equivalent of a
prefix-stripping proxy rule for `/VoxHumana/`, `client_max_body_size`/upload-size
limit raised to ≥1 GB, and generous read/send timeouts for large uploads. Ask
BYU IT to confirm all three explicitly if you don't control that layer yourself.

---

## 9. HTTPS with Let's Encrypt [ONE-TIME]

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.byu.edu
```

Certbot will automatically update the nginx config and set up auto-renewal.

Note: BYU IT may require using their own certificate infrastructure instead of
Let's Encrypt. Check with BYU IT before proceeding.

---

## 10. Disk space management

Cleanup runs automatically — no manual intervention needed under normal operation.

**Immediately after every job completes** (success or failure), the app deletes:
- The uploaded audio file
- `mfa_corpus/`  — copy of the audio used as MFA input (~same size as upload)
- `mfa_temp/`    — MFA working files (can be large; ~2–5× audio size)

This recovers 1–3 GB per job right away.

**What remains in the job directory after cleanup:**
- `whisper_output/`  — Whisper JSON, plain-text transcript, utterance TextGrid (small)
- `mfa_output/`      — word/phone-aligned TextGrid, `oovs_found.txt` if any (small)
- `newfave_output/`  — formant CSVs (small)
- `processing_log.txt` — per-job log included in the user's download zip (small)
- `error.log`        — full traceback, only present if the job failed (small)

**Job directories expire automatically** after 72 hours. At the end of every job,
`_expire_old_jobs()` sweeps `data/jobs/` and deletes any directory whose
last-modified time is older than the `JOB_RETENTION_HOURS` constant (currently 72).

**Server logs are permanent.** Every job writes two logs to `data/logs/`, which is
outside `data/jobs/` and is never touched by the cleanup sweep:
- `data/logs/YYYY-MM/<job_id>.txt` — full diagnostic log (settings, timings, errors)
- `data/logs/summary.jsonl`        — one JSON line per job for analytics

Monitor `data/logs/` growth over time. At ~1 KB per job, it takes many thousands
of jobs to become significant, but it is never auto-deleted.

If the server crashes mid-job, orphaned audio files (uploaded audio with no
completed output) are detected and deleted the next time any job finishes.

---

## 11. Verifying the deployment

Run a test job end-to-end using the CLI (no web server needed):
```bash
uv run python main.py data/test1/UT007-Aiden.wav data/test_deploy_check
```

Expected output (the CLI does not clean up intermediates, so all folders will be present):
- `data/test_deploy_check/whisper_output/UT007-Aiden.json` — Whisper transcript
- `data/test_deploy_check/whisper_output/UT007-Aiden.txt` — plain-text transcript
- `data/test_deploy_check/whisper_output/UT007-Aiden.TextGrid` — utterance boundaries
- `data/test_deploy_check/mfa_corpus/` — MFA input copy (large; safe to delete after testing)
- `data/test_deploy_check/mfa_temp/` — MFA working files (large; safe to delete after testing)
- `data/test_deploy_check/mfa_output/UT007-Aiden.TextGrid` — word/phone alignment
- `data/test_deploy_check/mfa_output/oovs_found.txt` — OOV words (if any)
- `data/test_deploy_check/newfave_output/` — formant CSV files

Note: `processing_log.txt` and server logs are only written by the web app, not the CLI.

Then verify the web server is reachable and can accept a job via the browser.

**If deployed under a sub-path (see §8a), also check this before handing the URL
to anyone** — it catches a missing/wrong `VXH_ROOT_PATH` in seconds, without
needing to run a full job:

```bash
# 1. The served page must show YOUR sub-path here, not an empty string:
curl -s https://your-domain.byu.edu/VoxHumana/ | grep 'const ROOT_PATH'
#   expect: const ROOT_PATH = "/VoxHumana";

# 2. A content file must load through the PUBLIC url (this is what the
#    About/Guide/Cite/FAQ tabs actually fetch):
curl -s -o /dev/null -w "%{http_code}\n" https://your-domain.byu.edu/VoxHumana/content/about.md
#   expect: 200

# 3. The API must be reachable through the PUBLIC url too:
curl -s -o /dev/null -w "%{http_code}\n" -X POST https://your-domain.byu.edu/VoxHumana/api/jobs
#   expect: 422 (missing required fields is fine — this just confirms the route is hit)
```

If check 1 shows an empty string, or checks 2/3 return 404, `VXH_ROOT_PATH` is
unset or doesn't match the public path — see §6.

### Testing sub-path deployment fully offline (no live server needed)

The curl checks above need a real deployed server. To test the full
`ROOT_PATH` wiring — every content tab, every help drawer, the API routes —
before ever deploying, run the app locally with `VXH_ROOT_PATH` set behind a
small reverse proxy that mirrors the prefix-stripping described in §8a.
Running uvicorn alone on `localhost` can't reproduce a URL like
`localhost:8080/VoxHumana/` — uvicorn's own routes are always unprefixed
(that's what production's real proxy expects too, since it strips the
prefix before forwarding). `scripts/local_proxy.py` is that missing piece —
stdlib only, no nginx install needed:

```bash
# Terminal 1: the app itself, believing it's deployed under /VoxHumana
VXH_ROOT_PATH=/VoxHumana uv run uvicorn web.app:app --host 127.0.0.1 --port 8001

# Terminal 2: a proxy on :8080 that strips /VoxHumana before forwarding to
# :8001, exactly like the production reverse proxy in §8a
VXH_ROOT_PATH=/VoxHumana uv run python scripts/local_proxy.py
```

Then browse to `http://localhost:8080/VoxHumana/` and click through every
tab and every "?" help drawer, watching the Network tab for any request that
goes out *without* the `/VoxHumana` prefix — that's always a sign some path
in `web/static/index.html` was hardcoded instead of using `${ROOT_PATH}` /
`__ROOT_PATH__`. This exact bug class (a new fetch or asset reference added
later, forgetting the prefix) is easy to reintroduce — it happened once
already with `DRAWER_META`'s help-drawer paths, which were fixed to match
`TAB_PATHS`'s pattern. Grepping `web/static/index.html` for `fetch(`,
`href=`, `src=`, and `window.location` and confirming every internal one
uses `ROOT_PATH` is the fastest way to catch a repeat before it ships.

---

## 12. Updating VoxHumana

After every update, the minimum steps are:

```bash
git pull origin main
uv sync                          # installs any new Python dependencies
sudo systemctl restart voxhumana
```

`uv sync` reads the committed `uv.lock` file and brings the environment into
exact agreement with it — new packages are installed, removed packages are
uninstalled. No manual pip commands needed.

**Check the CHANGELOG before restarting.** Some updates require extra steps
beyond `uv sync`. After each pull, skim `CHANGELOG.md` for notes flagged as
requiring manual action. Common cases:

- **New MFA acoustic model or dictionary** (e.g., adding a new language):
  ```bash
  conda run -n aligner mfa model download acoustic <model_name>
  conda run -n aligner mfa model download dictionary <model_name>
  ```

- **New version of MFA**: create a conda environment for it (see section 3).

- **New Whisper model size added as a user option**: pre-download it so the
  first user doesn't wait:
  ```bash
  uv run python -c "import whisper; whisper.load_model('<model_name>')"
  ```

- **New system package required**: check the CHANGELOG note and install via
  `apt` before restarting.

If the CHANGELOG doesn't flag anything extra, `git pull && uv sync && restart`
is all that's needed.

---

## 13. Accessing log files

Every job writes a diagnostic log to `data/logs/` on the server. When users
report problems, you'll need these to diagnose what went wrong.

**Log locations on the server:**
- `data/logs/YYYY-MM/<job_id>.txt` — full log for one job (settings, step
  timings, tool versions, full error traceback if it failed)
- `data/logs/summary.jsonl`        — one JSON line per job, all-time

**Granting Joey SSH access [ONE-TIME]:**

Add Joey's public key to the server user's authorized keys:
```bash
# On the server, as the vxhuser (or ask IT to do this):
mkdir -p ~/.ssh
echo "<joey's public key>" >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
```

Joey's public key is at `~/.ssh/id_ed25519.pub` (or `id_rsa.pub`) on his
machine. Run `cat ~/.ssh/id_ed25519.pub` locally to get it.

**Reading logs remotely:**

Once SSH access is set up, Joey can pull logs to his local machine with:
```bash
# Pull all logs for a given month
scp -r vxhuser@your-server:/path/to/VoxHumana/data/logs/2026-06 ~/vxh_logs/

# Or pull a single job's log by job ID
scp vxhuser@your-server:/path/to/VoxHumana/data/logs/2026-06/260601_Bourdon_Flute.txt .
```

Or read a log in-place over SSH without copying it:
```bash
ssh vxhuser@your-server "cat /path/to/VoxHumana/data/logs/2026-06/260601_Bourdon_Flute.txt"
```
