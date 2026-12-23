# Room tour images

Use Python 3.12 with opencv-python-headless, numpy, yt-dlp[default], Node and an authenticated GitHub CLI. Run from a scratch directory outside the repository.

1. Check permission for each tour in room-details.json. Run python /path/to/Tools/RoomImages/extract.py VIDEO_ID_1 VIDEO_ID_2. Only silent video streams are requested.
2. Review the contact sheets in work. Each tile represents the strongest sharpness and exposure score in a short interval. The matching JSON gives score and seconds. Check full frames for blur, people, room layout, weather and duplicates. Use 5–10 timestamps across both tours. Copy riviera.json to a new plan alongside it. Frame entries give label, zero-based approved video index and seconds.
3. Run python /path/to/Tools/RoomImages/publish.py /path/to/Tools/RoomImages/riviera.json for a local preview. Inspect the final JPEGs. Repeat with --publish for one atomic commit to larryreeve/dvc-copilot. Only use --include-config for the initial flag rollout. Sync the catalog before starting. No videos are published.

Set featureFlags.roomTourImagesEnabled to false in app-config.json and increment dataVersion to hide tour stills. Leave roomImagesEnabled on to keep the original gallery. Old clients continue using photoSets. New images receive new URLs.
