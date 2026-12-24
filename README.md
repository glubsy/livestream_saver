* Download Youtube livestreams from the very beginning to the end.
* Monitor a given channel for upcoming livestreams and download them automatically when they become active.

Cookies (in Netscape format) are needed to access membership-only videos as well as age-restricted videos (which would also mean that you sold your soul to Youtube and your account is "verified"). You may use [this](https://github.com/hrdl-github/cookies-txt) or [that](https://github.com/dandv/convert-chrome-cookies-to-netscape-format) depending on the browser you used to log into that dis-service.

The example files from the `config` directory should be copied to `$HOME/.config/livestream_saver/` and updated manually:
* `livestream_saver.cfg`
* `ytdlp_config.json`
* `.env`


> [!IMPORTANT]
> `yt-dlp` is now used to probe livestream metadata and available formats before downloading.
> 
> By default, the project still uses its native downloader to fetch segments, but you can opt into using `yt-dlp` as the downloader as well with the `use_ytdl` setting from the config file.
> 
> The `ytdlp_config.json` file holds the default options passed to `yt-dlp` as defined in their [Readme.md](https://github.com/yt-dlp/yt-dlp#embedding-examples). It should be placed in `$HOME/.config/livestream_saver/ytdlp_config.json` and edited, otherwise the default provided template will be used as fallback.
> 
> Some `yt-dlp` options are intentionally ignored during probing, such as format-selection settings, because livestream_saver performs its own format selection after collecting the full list of available formats.
>
> `live_from_start` deserves special care: due to a current `yt-dlp` bug, enabling `live_from_start` while also passing cookies can make `yt-dlp` fail with `No video formats found`. In practice, if you want `live_from_start`, you should avoid passing cookies to `yt-dlp`. If you keep `live_from_start` commented out and do pass cookies, `yt-dlp` will usually expose HLS streams only, which livestream_saver can still use for probing and downloading. Otherwise it will download DASH streams, which is what is currently recommended if you need access to private streams.

# Monitoring a channel

Monitor a given Youtube channel for any upcoming livestream by requesting the channel's *videos* and *community* tabs every few minutes or so. 
It should automatically download a live stream as soon as one is listed as being active in any of said tabs.

Basic usage example: `python livestream_saver.py monitor --cookies /path/to/cookies.txt CHANNEL_URL`

```
> python3 livestream_saver.py monitor --help

usage: livestream_saver.py monitor [-h] [--log-level {DEBUG,INFO,WARNING,ERROR,CRITICAL}] [-c CONFIG_FILE] [--cookies COOKIES_PATH] [-q MAX_VIDEO_QUALITY] [-o OUTPUT_DIR]
                                   [--channel-name CHANNEL_NAME] [-s SECTION] [-d] [-n] [-k] [--scan-delay SCAN_DELAY] [--email-notifications] [--skip-download]
                                   [--ignore-quality-change] [--max-simultaneous-streams MAX_SIMULTANEOUS_STREAMS]
                                   [YOUTUBE_CHANNEL_URL]

positional arguments:
  YOUTUBE_CHANNEL_URL   The Youtube channel to monitor for live streams. Either a full youtube URL, /channel/ID, or /c/name format. (default: None)

options:
  -h, --help            show this help message and exit
  --log-level {DEBUG,INFO,WARNING,ERROR,CRITICAL}
                        Log level. (Default: INFO)
  -c CONFIG_FILE, --config-file CONFIG_FILE
                        Path to config file to use. (Default: ~/.config/livestream_saver/livestream_saver.cfg)
  --cookies COOKIES_PATH
                        Path to Netscape formatted cookies file.
  -q MAX_VIDEO_HEIGHT, --max-video-height MAX_VIDEO_HEIGHT
                        Use best available video resolution up to this height in pixels. Example: "360" for maximum height of 360p. Get the highest available resolution by
                        default.
  -o OUTPUT_DIR, --output-dir OUTPUT_DIR
                        Output directory where to save channel data. (Default: CWD)
  --channel-name CHANNEL_NAME
                        User-defined name of the channel to monitor. Will fallback to channel ID deduced from the URL otherwise.
  -s SECTION, --section SECTION
                        Override values from the section [monitor NAME] found in config file. If none is specified, will load the first section in config with that name
                        pattern. (default: None)
  -d, --delete-source   Delete source segment files once the final merging of them has been done. (default: False)
  -n, --no-merge        Do not merge segments after live streams has ended. (default: False)
  -k, --keep-concat     Keep concatenated intermediary files even if merging of streams has been successful. Only useful for troubleshooting. (default: False)
  --scan-delay SCAN_DELAY
                        Interval in minutes to scan for channel activity. (Default: 15.0)
  --email-notifications
                        Enables sending e-mail reports to administrator. (Default: False)
  --skip-download       Skip the download phase (useful to run hook scripts instead). (Default: False)
  --ignore-quality-change
                        If stream resolution changes during live-stream, keep downloading anyway. (Default: False)
  --max-simultaneous-streams MAX_SIMULTANEOUS_STREAMS
                        If more than one stream is being broadcast, download up to this number of videos simultaneously. (Default: 2)
```

# Downloading a live stream

Downloads an active Youtube livestream specified by its URL.

Basic usage example: `python livestream_saver.py download --cookies /path/to/cookies.txt VIDEO_STREAM_URL`

```
> python3 livestream_saver.py download --help

usage: livestream_saver.py download [-h] [--log-level {DEBUG,INFO,WARNING,ERROR,CRITICAL}] [-c CONFIG_FILE] [--cookies COOKIES_PATH] [-q MAX_VIDEO_HEIGHT] [-o OUTPUT_DIR] [-d | -n] [-k] [--scan-delay SCAN_DELAY] [--email-notifications] [--skip-download] YOUTUBE_VIDEO_URL

positional arguments:
  YOUTUBE_VIDEO_URL     Youtube video stream URL to download.

optional arguments:
  -h, --help            show this help message and exit
  --log-level {DEBUG,INFO,WARNING,ERROR,CRITICAL}
                        Log level. (Default: INFO)
  -c CONFIG_FILE, --config-file CONFIG_FILE
                        Path to config file to use. (Default: ~/.config/livestream_saver/livestream_saver.cfg)
  --cookies COOKIES_PATH  Path to Netscape formatted cookies file.
  -q MAX_VIDEO_HEIGHT, --max-video-height MAX_VIDEO_HEIGHT
                        Use best available video resolution up to this height in pixels. Example: "360" for maximum height of 360p. Get the highest available resolution by default.
  -o OUTPUT_DIR, --output-dir OUTPUT_DIR
                        Output directory where to write downloaded chunks. (Default: CWD)
  -d, --delete-source   Delete source files once final merge has been done. (default: False)
  -n, --no-merge        Do not merge segments after live streams has ended. (default: False)
  -k, --keep-concat     Keep concatenated intermediary files even if merging of streams has been successful. Only useful for troubleshooting. (default: False)
  --scan-delay SCAN_DELAY
                        Interval in minutes to scan for status update. (Default: 2.0)
  --email-notifications
                        Enable sending e-mail reports to administrator. (Default: False)
  --skip-download       Skip the download phase (useful to run hook scripts instead). (Default: False)
```

# Filtering monitored streams

In `[monitor]` or a `[monitor CHANNEL]` section, use `allow_title_regex` and
`block_title_regex` for the title, and `allow_description_regex` and
`block_description_regex` for the description. For example:

```ini
allow_title_regex = ^Live High-Definition Views
```

Patterns use Python regular-expression syntax without `/` delimiters and are
case-insensitive. All configured allow options must match their respective
fields; any matching block option rejects the stream. When a filter's metadata
is unavailable, that filter permits the stream. Channel-specific settings
override the corresponding `[monitor]` settings; use `''` to clear one.
The former monitor-level `allow_regex` and `block_regex` options are no longer
supported. Move those patterns to the title or description options that match
your intended behavior. Hook and webhook regex options remain separate.

# Merging segments

The *download* sub-command above should automatically merge the downloaded segments once the live stream has ended. If it failed for whatever reason, this sub-command can be invoked on the directory path to the downloaded segments. That directory should be named something like "stream_capture_{VIDEO_ID}".

Basic usage example: `python livestream_saver.py merge /path/to/stream_capture_{VIDEO_ID}` (Windows users should use `py livestream_saver.py`)

For native downloads, `vid` and (for separate audio) `aud` normally live inside
that capture directory. If an older download placed them directly in the output
directory instead, pass that directory to `merge`, or move its segment directories
and metadata into the corresponding capture directory first. Check that the
segments belong to the same stream before merging.

```
> python3 livestream_saver.py merge --help

usage: livestream_saver.py merge [-h] [--log-level {DEBUG,INFO,WARNING,ERROR,CRITICAL}] [-c CONFIG_FILE] [-d] [-k] [-o OUTPUT_DIR] PATH

positional arguments:
  PATH                  Path to directory holding vid/aud sub-directories in which segments have been downloaded as well as the metadata.txt file.

optional arguments:
  -h, --help            show this help message and exit
  --log-level {DEBUG,INFO,WARNING,ERROR,CRITICAL}
                        Log level. (Default: INFO)
  -c CONFIG_FILE, --config-file CONFIG_FILE
                        Path to config file to use. (Default: ~/.config/livestream_saver/livestream_saver.cfg)
  -d, --delete-source   Delete source files (vid/aud) once final merging of streams has been successfully done. (default: False)
  -k, --keep-concat     Keep concatenated intermediary files even if merging of streams has been successful. This is only useful for debugging. (default: False)
  -o OUTPUT_DIR, --output-dir OUTPUT_DIR
                        Output directory where to write final merged file. (default: None)
```

# Dependencies

* python >= 3.10
* yt-dlp (preferrably always the latest version)
* (optional) some [POT provider](https://github.com/Brainicism/bgutil-ytdlp-pot-provider)
* (optional) `bgutil-ytdlp-pot-provider` yt-dlp plugin to talk to an external POT provider
* (optional) `yt-dlp-ejs` for enhanced yt-dlp extraction support
* [pytube](https://github.com/pytube/pytube) 10.9.2
* ffmpeg (and ffprobe) to concatenate segments and merge them into one file 
* [Pillow](https://pillow.readthedocs.io/en/stable/installation.html) (optional) to convert webp thumbnail
* filetype

# Installation

* Clone this repository to your local machine `git clone https://github.com/glubsy/livestream_saver.git`

* Setup a virtual environment to install dependencies into and activate the venv:

```
python3 -m venv venv  # or virtualenv -p python3 venv
source ./venv/bin/activate
pip3 install -r requirements.txt
```

* If you want more reliable extraction support for yt-dlp, install the optional dependencies as well (recommended):

```
pip3 install -r requirements-opt.txt
```

* If you install from the Python package metadata instead, the optional POT-related extras are available with:

```
pip3 install .[pot]
```

* If you don't want to use a venv (to avoid having to activate the venv everytime you need to start the program, with `source /path/to/venv/bin/activate`), you *could* install dependencies system-wide. Remember to use `sudo pip3` then.

## Docker container

If you prefer to build and use a container image, look at the Readme inside the `docker` directory.

A prebuilt Docker image is available at https://hub.docker.com/r/glubsy/livestream_saver (it can be referenced in docker-compose also)

# Configuration

The template config file `livestream_saver.cfg` is provided as an example. The default path should be `$HOME/.config/livestream_saver/livestream_saver.cfg` (On Windows, it is read directly from your base user directory).
A lot of options can be overriden via command line arguments. See the --help message for details.

A monitor section for a specific channel can be invoked from the CLI with `--section NAME` where `NAME` is the same string of characters from `[monitor NAME]` in the config file. This helps having one central config file.
If none is specified as argument on the command line, the first section found with this pattern will be loaded. If there is no such section, the variables from the `[monitor]` section will be used as normal.

## Hooks on events

You can spawn a process of your choosing on various events (see config file template). This can be useful to spawn youtube-dl (yt-dlp) in parallel for example.
These hooks can only be specified in a config file. Example:
```ini
# Call this program whenever a download is starting (the live stream might be pending still)
on_download_initiated = yt-dlp --add-metadata --embed-thumbnail --wait-for-video 5 %VIDEO_URL%
```
The following place-holders will be replaced by the corresponding value (more will be added in the future):
- `%VIDEO_URL%`: the URL of the live stream being currently downloaded
- `%COOKIES_PATH%`: the path to the cookie file you have specified (in config, or CLI argument)

Each section (`[monitor]`, `[download]` and `[monitor CHANNEL]`) can have a different value for the same option / event. The `[DEFAULT]` section is only used as a fallback if none of them have an expected value specified. The `[monitor CHANNEL]` section will override any value from the `monitor` section, so you can specify different programs for different channels for example.
The command can be disabled and its output logged with the following options (placed in the **same section** as the affected command). Additionally, regex can be used to narrow own when to spawn a command based on the targeted video's metadata:
```ini
# Disable spawning the command above (same as commenting the command out)
on_download_initiated_command_enabled = false

# Log command's output (both stdout & stderr)
on_download_initiated_command_logged = true

# The command will only spawn if this matches the video title:
on_download_initiated_command_allow_title_regex = ".*archiv.*|.*sing.*"

# The command will not spawn if this matches the description:
on_download_initiated_command_block_description_regex = ".*pineapple.*|.*banana.*"
```
Hooks and webhooks also accept `allow_description_regex` and `block_title_regex`
suffixes. Their existing `allow_regex` and `block_regex` suffixes still match
either field. All configured allow filters must match, and any block match wins.
You can also skip the downloading phase every time with the following option:
```ini
# Skip download phase and only run the subprocess when a stream has started
skip_download = true
```
This is useful if you only want to run yt-dlp (or any other program) when livestream_saver has detected an active broadcast but you don't care about downloading with livestream_saver. This option in particular can be specified in **any** section, even on the command line with argument `--skip-download`.

## Web Hooks

Similar to hook commands above, web hooks can call a specific URL with a POST HTTP request and the corresponding JSON payload.
Therefore, we need two keys for each webhook: `*_webhook` with the POST payload (a JSON), and `*_webhook_url` with the endpoint URL (and secret tokens). 
Then, the same key format applies as for hook commands: `on_upcoming_detected_command` becomes `on_upcoming_detected_webhook`.

For security purposes, any environment variable key starting with `webhook_url` in their name will be placed a virtual `[env]` section, so they can be defererenced by interpolation in other sections in the config file.

Example: `export webhook_url_discord="https://discord.com/api/webhooks/xxx/yyy"` then in the config file:
```ini
[common]
webhook_data_upcoming = {SEE TEMPLATE EXAMPLES}
webhook_data_live = {SEE TEMPLATE EXAMPLES}

[webhook]
webhook_url_discord = ${env:webhook_url_discord}

[monitor a_channel]
on_upcoming_detected_webhook = ${webhook:webhook_data_upcoming}
on_upcoming_detected_webhook_url = ${common:webhook_url_discord}

on_download_initiated_webhook = ${webhook:webhook_data_live}
on_download_initiated_webhook_url = ${common:webhook_url_discord}
```

The `webhook_data` keys should be valid JSON enclosed in quotes.
The following placeholders variables will be replaced with the corresponding values (whenever they are available):

```
%TITLE% => title of the video
%AUTHOR% => video author / channel name
%VIDEO_URL% => the URL to the video player page
%DESCRIPTION% => 200 first characters of the video description
%THUMBNAIL_URL% => URL to the best available thumbnail for the video
%VIDEO_ID% => the unique video ID
%START_TIME% => (upcoming videos only) "Scheduled for " + time as GMT+0
%LOCAL_SCHEDULED% => (upcoming videos only) scheduled time as the author's time zone, eg. "December 22, 11:00 AM GMT+9"
%LIVE_STATUS% => (upcoming videos only) eg. "This live event will begin in 3 hours" or "This is a member-only video"
%LIVE_STATUS_SHORT% => (upcoming videos only) shorter version of the above, eg. "Live in 3 hours"
%ISLIVECONTENT% => "Live Stream", or "Video" if it is a VOD
%ISLIVENOW% => "Broadcasting!" if currently live, otherwise "Waiting"
%ISMEMBERSONLY% => "Members only" if only your cookies allowed access
```

## E-mails

Whenever a crash, or an error occurs, the program should send you a notification at the configured e-mail address via the configured smtp server.

The e-mail options can only be specified via environment variables, as shown in the `.env_example` file.

Example: ```export SMTP_SERVER="my.smtp.server"; export SMTP_LOGIN="john"; export SMTP_PASSWORD="hunter2"```

Login and password are not mandatory. That depends on your smtp server configuration.


## Testing notifications
You can send a test e-mail and a blank web hook notification with this sub-command: 
```
livestream_saver.py test-notification --log DEBUG
```
Note that only the `webhook_url` and `webhook_data` key/value pairs from the `[webhook]` section will be loaded and tested.


# Known issue

Youtube may log you out if you actively use the session from which you have exported the cookies (in your web browser). See [issue and workarounds here](https://github.com/yt-dlp/yt-dlp/issues/8227).

As of 2024/02/15 simply exporting cookies from an "incognito" session seems to reduce the chances of experiencing this issue.

This is beta software. It should work, but in case it doesn't, feel free to report issues. Better yet, fix them yourself and submit a merge request. Keep in mind that these mega corporations will often attempt to break our things.

# TODO

* Better stream quality selection (webm, by fps, etc.).
* Use other libs (yt-dlp, streamlink) as backends for downloading fragments.
* Add proxy support.
* Fetch segments in parallel to catch up faster (WIP).
* Make sure age-restricted videos are not blocked (we rely on Pytube for this).
* Monitor Twitch channels.
* Make web interface.

# License

GPLv3
