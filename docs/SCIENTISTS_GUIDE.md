# Scientists Read Drosie: How to Add Scientists, Videos and Your Own Video

You do not need to write code. Everything on the page is controlled by one data file, **`data/scientists.json`**, plus the files you upload to the `videos/` and `images/scientists/` folders. You can do all of it in your web browser on GitHub.

## What controls what

| You want to change | Edit this |
|---|---|
| Add or remove a scientist's video | `data/scientists.json` (the `"scientists"` list) |
| Put your own introduction video on the page | `data/scientists.json` (the `"creatorVideo"` block) |
| Add a new research topic or language to the filters | `data/scientists.json` (the `"filters"` block) |
| Upload a video file, caption file or transcript | the `videos/` folder |
| Upload a scientist's photo (with permission) | the `images/scientists/` folder |
| Page wording | `scientists.html` |

The page never shows an entry unless it says `"permissionConfirmed": true`. **Only set that after the scientist has agreed in writing (an email is fine) to publish this exact video, their name, affiliation and, if used, their photo.**

## 1. Before you publish anything (checklist)

- [ ] The scientist agreed in writing to publish the video, name, affiliation, and bio text (keep the email).
- [ ] They agreed to a photo, if you show one (otherwise leave the photo out; a neat initials circle appears instead).
- [ ] No institutional logos anywhere. Do not add them.
- [ ] The video is 1 to 2 minutes, in landscape, with clear sound.
- [ ] You have captions (.vtt file) or a transcript. Please provide at least one.
- [ ] Nothing in the video shows or names children.
- [ ] The affiliation wording is exactly what the scientist gave you.
- [ ] The scientist knows they can ask for removal at any time (the page says so).

## 2. Add a scientist (step by step)

1. **Prepare the files.** Rename the video to something simple, for example `videos/maria-silva-read-page-12.mp4`. (Videos can also be hosted on YouTube or Vimeo; see "Hosting options" below.)
2. **Upload the files.** On GitHub open the repository, go to the `videos` folder, choose **Add file, Upload files**, drop the video, caption file (`.vtt`) and optional transcript, then **Commit changes**. Do the same for a photo in `images/scientists/` if permitted.
3. **Open the template.** Open `data/scientists.template.json` and copy the object under `"scientistEntry"` (from its opening `{` to its closing `}`).
4. **Paste into the data file.** Open `data/scientists.json`, click the pencil (Edit). Paste inside the square brackets of `"scientists": [ ... ]`. If there is already an entry, put a **comma** between the entries.
5. **Fill in the values.** Replace each `<angle bracket>` text. Delete the optional lines you do not need. Set `"permissionConfirmed": true` last.
6. **Check it.** Commit, wait about a minute, then open `https://drosiesworld.com/scientists.html?check=1`. The page lists any problem in plain words (for example, a missing comma shows as "The gallery could not be loaded"; a missing field is named). Fix and repeat until it reports no problems.

### The fields

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Short unique name, lowercase with dashes (`maria-silva`) |
| `permissionConfirmed` | **yes, must be `true`** | Without it the entry is hidden |
| `name`, `affiliation`, `country` | yes | As the scientist wants them shown |
| `position` | no | For example "PhD student" |
| `researchInterests` | no | A list of short phrases |
| `topics` | recommended | One or more values from `filters.topics` (used by the topic filter) |
| `category` | yes | Exactly one of: `Read with Drosie`, `Ask a Scientist`, `Meet a Scientist` |
| `language` | yes | The language of the video, for example `English` |
| `videoTitle` | yes | Title shown above the video |
| `video.src` or `video.url` | yes (one of them) | `src`: a file you uploaded (`videos/...mp4` or `.webm`). `url`: a YouTube or Vimeo link |
| `video.poster` | no | Preview image for a local video |
| `video.captions` | recommended | A `.vtt` caption file you uploaded (local videos) |
| `video.transcript` or `video.transcriptUrl` | recommended | Transcript text (use `\n\n` between paragraphs), or a `.txt` file you uploaded |
| `bio` | yes | Two to four friendly sentences approved by the scientist |
| `photo`, `photoPermission`, `photoAlt` | no | Photo path, `true` only with permission, and a short description |
| `profileUrl`, `profileLabel` | no | Their chosen professional link (must start with `https://`) |

## 3. Replace the temporary creator video

In `data/scientists.json`, fill the `"creatorVideo"` block, for example for a file you uploaded:

```json
"creatorVideo": {
  "title": "Hello from Shahira",
  "src": "videos/shahira-intro.mp4",
  "poster": "",
  "captions": "videos/shahira-intro-en.vtt",
  "captionsLang": "en",
  "captionsLabel": "English",
  "transcript": "Paste the transcript here.",
  "transcriptUrl": ""
}
```

Or for YouTube/Vimeo, set `"src": ""` and `"url": "https://www.youtube.com/watch?v=..."`. As soon as a valid video is present the "Temporary placeholder" box is replaced automatically.

## 4. Hosting options for the videos

| Option | When to use | Notes |
|---|---|---|
| **Upload the file** to `videos/` | Short clips (under about 50 MB) | GitHub Pages rejects files over 100 MB and slows down if the repository grows past about 1 GB. Compress with a free tool such as HandBrake (720p, "Fast" preset). Supports your own caption file. |
| **YouTube** (unlisted is fine) | Longer or many videos | Paste the normal link in `video.url`. It plays in YouTube's privacy-enhanced mode, and only after the visitor presses "Load video player". Add transcript text in the data file. Captions are managed in YouTube Studio. |
| **Vimeo** | Same | Same idea; the player is loaded with Do-Not-Track. |

Other websites are not accepted for security reasons. Videos never play by themselves.

## 5. Captions in one minute

1. Upload the video to YouTube as **unlisted**, open YouTube Studio, then **Subtitles**. Automatic captions appear after processing; edit them for accuracy.
2. Choose **Download** and save as `.vtt` (or `.srt`; free converters change `.srt` to `.vtt`).
3. Upload the `.vtt` file to the `videos/` folder and put its path in `video.captions`.
4. The text of the captions also makes a good transcript.

## 6. Add a new topic or language to the filters

In `data/scientists.json` under `"filters"`, add the new word to `"topics"` or `"languages"` (keep it in quotes and add commas between items). If you use a topic or language in an entry that is not in the list, it is still added to the filter automatically, but adding it to the list keeps the order tidy.

## 7. Remove or hide an entry

Change `"permissionConfirmed"` to `false` (hides it, keeps it in the file) or delete the whole entry. Delete the uploaded files from `videos/` too if the scientist asked for removal.

## 8. Common mistakes

- A missing comma between entries, or a comma after the last entry, breaks the file. The page then says the gallery could not be loaded. Paste the file into a free JSON checker such as jsonlint.com to find the line.
- Use straight quotes `"`, not curly quotes.
- File names are case-sensitive: `Video.mp4` and `video.mp4` are different.
- Wait a minute after committing for GitHub Pages to update, then refresh the page.

## 9. Preview on your computer (optional)

Opening the page by double-clicking blocks the data file (browser rule). Instead run `python3 -m http.server 8000` in the project folder and open `http://localhost:8000/scientists.html?check=1`.

## 10. What the page guarantees

- Entries without `permissionConfirmed: true` are never shown.
- Photos are shown only with `photoPermission: true`. There is no field for institutional logos.
- Text from the data file is always displayed as plain text (no HTML), so it cannot run code.
- Only local files, YouTube and Vimeo are accepted as video sources; nothing autoplays; third-party players load only after a click.
- The page asks children for no information.

## 11. Testing

`node tests/site/scientists.test.js` checks the empty state, the email button and subject, filters, players, validation and mobile layout, using a fictional fixture (`tests/site/fixtures/scientists-fixture.json`) that is never published.
