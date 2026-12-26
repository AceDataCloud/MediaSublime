<img src="artwork/ace-media-tasks.png" alt="AceMediaTasks" width="80" height="80">

# AceMediaTasks

Insert an existing media task's output into a Markdown document in Sublime Text. The command replaces your selected task ID, or inserts at the caret. Images use Markdown image syntax. Audio and video use links. A task with several results lets you choose which asset to use.

![Sublime Text shows the Nano Banana service image in the command palette](screenshots/service-picker.png)

## Install the author release

1. Download `AceMediaTasks.sublime-package` from the [latest author release](https://github.com/AceDataCloud/MediaSublime/releases/latest).
2. In Sublime Text, choose **Preferences → Browse Packages**. Move up one directory from `Packages` and place the downloaded file in `Installed Packages`.
3. Restart Sublime Text and look for **Ace Media Tasks: Insert Result as Markdown** in the Command Palette.

For a source installation, clone this repository as `AceMediaTasks` directly inside `Packages`. The default Package Control listing is pending review in [#9682](https://github.com/sublimehq/package_control_channel/pull/9682).

## Configure `service_tokens`

The plugin needs an application token to look up an existing task. If you start Sublime Text with `ACEDATACLOUD_API_TOKEN` set, you can leave `service_tokens` empty.

To use different tokens for individual services, open **Preferences: AceMediaTasks Settings** from the Command Palette. In the **User** pane, map each service key from the table below to its [application token](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen). Paste the token without the `Bearer` prefix. Keep this file private.

```json
{
    "service_tokens": {
        "suno": "YOUR_SUNO_APPLICATION_TOKEN",
        "seedream": "YOUR_SEEDREAM_APPLICATION_TOKEN"
    }
}
```

In this example, Suno and Seedream use their own tokens. Other services use the environment variable. If neither is set for the selected service, the command asks you to configure a token before sending a request.

| Service | Settings key | Result |
| --- | --- | --- |
| ACE Music | `acemusic` | Audio link |
| Suno | `suno` | Audio link |
| Nano Banana | `nano-banana` | Image |
| GPT Image | `openai` | Image |
| Seedream | `seedream` | Image |
| FLUX | `flux` | Image |
| Seedance | `seedance` | Video link |
| Kling | `kling` | Video link |
| Veo | `veo` | Video link |
| Hailuo | `hailuo` | Video link |
| HappyHorse | `happyhorse` | Completed video link |
| Wan | `wan` | Completed video link |

## Use the command

Select a task ID in a document or place the caret where you want the link. Pick a service from **Ace Media Tasks: Insert Result as Markdown**, or search for the product name to open its command directly. Confirm the task ID. The service picker shows product artwork. The plugin checks the task ID in the response and inserts only a public HTTPS asset link.

New picker artwork comes from the corresponding product projects. [HappyHorse](https://github.com/AceDataCloud/HappyHorseDify/blob/eb30867fe822a2c3740d2c5f0b11dbf59692c641/_assets/icon.jpg) · [Wan](https://github.com/AceDataCloud/WanDify/blob/df6a5a0b7fc575f2c5305bda394686b66e6c8ca1/_assets/icon.png)

## Network access

The command sends the task ID to the selected service's `/tasks` endpoint on `https://api.acedata.cloud`, with that service's bearer token. A lookup can return an unfinished task, an error, or results containing only inline image data. Run the command again when a finished asset URL is available. The plugin inserts the URL into your document without downloading the media. Opening or sharing that document can expose the asset URL to its readers.
