# YouTube packaging (AVERO 09)

Applies only when YouTube delivery is requested. It sets no rules for frames inside the video.

- **Audience and upload:** English, Science & Technology, unlisted, no subscriber notification. Verify the actual audience before writing `"made_for_kids": false`. Do not use this workflow for a video directed at children or when the audience is uncertain. The existing uploader declares synthetic media and verifies the channel and resulting visibility.
- **Title:** Up to 70 characters. The first 60 should form an understandable, specific hook. No misleading claims.
- **Description:** Open with two or three concise lines describing what the viewer will learn. Add relevant source links and attributions where needed. Add chapter timestamps only when they're useful and meet YouTube's rules: start at `00:00`, at least three chapters, each 10 seconds or longer. Do not invent chapters for a short clip that doesn't have them. Put exactly six distinct, relevant hashtags on the final line.
- **Tags:** Exactly five distinct search phrases in the separate `tags` field, without the `#` prefix. Do not duplicate tags to pad the list.
- **Cover:** Generate two variants with the assistant image generator. Use one clear subject, a strong focal point, large English text of 2–4 words, high contrast, and a single accent color. No tiny text, fake interface clutter, or misleading imagery. Check readability at phone size and select the clearer variant. Save the selected cover, not a frame grabbed from the video, as `packaging/thumbnail-final.png`: 1280×720 and at most 2 MiB.
- **Files:** `packaging/youtube-metadata.json` contains `title`, `description`, `tags`, `language: "en"`, `category_id: "28"`, `privacy_status: "unlisted"` and `made_for_kids: false`. `packaging/captions.en.vtt` remains optional. Invalid packaging blocks upload.
