# Room tour images

Use macOS with Swift and Python 3.12 with opencv-python-headless, numpy, yt-dlp[default], Node and an authenticated GitHub CLI. Run from a scratch directory outside the repository.

1. Check permission for each tour in room-details.json. Run python /path/to/Tools/RoomImages/extract.py VIDEO_ID_1 VIDEO_ID_2. Only silent video streams are requested.
2. Review the contact sheets in work. Each tile represents the strongest sharpness and exposure score in a short interval. The matching JSON gives score, seconds, frame number and JPEG SHA-256. Check full frames at native resolution. Reject any visible text, people, personal identifiers, reflections of people, stretching or blur. Prefer wide, well-lit views showing the layout and sunny weather. Keep the original aspect ratio. Select 5–10 distinct frames. Record excluded videos and reasons when an entire tour fails review. Copy riviera.json to a new plan alongside it. Each reviewedFrames entry gives label, zero-based approved video index, frame number and reviewed JPEG SHA-256. The publisher checks the exact bytes and runs Apple Vision text, face and person detection. Inspect small lettering manually even if Vision passes.
3. Run python /path/to/Tools/RoomImages/publish.py /path/to/Tools/RoomImages/riviera.json for a local preview. Inspect the final JPEGs. Repeat with --publish for one atomic commit to larryreeve/dvc-copilot. Only use --include-config for the initial flag rollout. Sync the catalog before starting. No videos are published.

Set featureFlags.roomTourImagesEnabled to false in app-config.json and increment dataVersion to hide tour stills. Leave roomImagesEnabled on to keep the original gallery. Old clients continue using photoSets. New images receive new URLs.
