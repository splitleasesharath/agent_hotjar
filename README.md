# Hotjar/Loom Video Analysis Tool

Automated UX analysis tool for screen recordings from Hotjar, Loom, and other platforms. Downloads videos from URLs, extracts frames, identifies pain points, and sends comprehensive reports to Slack.

## Features

- **URL Support**: Download videos directly from Hotjar, Loom, and other platforms
- **Batch Processing**: Analyze multiple videos from a list of URLs
- **Automated Analysis**: Extract frames, identify sessions, detect rage clicks
- **Slack Integration**: Automatic report delivery to your Slack channel
- **Comprehensive Reports**: Pain points, responsiveness issues, user journey mapping

## Prerequisites

- Python 3.7+
- FFmpeg (for video processing)
- yt-dlp (for downloading videos)
- aria2c (optional, for faster downloads)

### Installation on Windows

1. **Install Python**: Download from [python.org](https://www.python.org/)

2. **Install FFmpeg**: 
   ```bash
   # Using winget
   winget install ffmpeg
   
   # Or download from https://ffmpeg.org/download.html
   ```

3. **Install yt-dlp**:
   ```bash
   pip install yt-dlp
   
   # Or download executable from https://github.com/yt-dlp/yt-dlp/releases
   # Place in: C:\Users\eCommedations Inc\Loom Downloader\
   ```

4. **Install aria2c** (optional, for faster downloads):
   ```bash
   # Download from https://aria2.github.io/
   # Place in: C:\Users\eCommedations Inc\Loom Downloader\
   ```

5. **Install Python dependencies**:
   ```bash
   pip install requests
   ```

## Usage

### 1. Analyze Video from URL

```bash
# Single video from URL
python analyze_from_url.py "https://www.loom.com/share/abc123"

# With Slack webhook
python analyze_from_url.py "https://app.hotjar.com/..." "YOUR_WEBHOOK_URL"
```

### 2. Analyze Local Video File

```bash
# Existing functionality still works
python auto_analyze_video.py "video.webm"
```

### 3. Batch Process Multiple URLs

Create a file with URLs (one per line):
```text
# urls.txt
https://www.loom.com/share/video1
https://www.loom.com/share/video2
https://app.hotjar.com/recordings/video3
```

Run batch analysis:
```bash
# Using Python
python analyze_from_url.py --batch urls.txt

# Using batch file (Windows)
analyze_urls.bat urls.txt

# With Slack webhook
python analyze_from_url.py --batch urls.txt "YOUR_WEBHOOK_URL"
```

### 4. Download Videos Only

```bash
# Download single video
python video_downloader.py "https://www.loom.com/share/abc123"

# Download with custom filename
python video_downloader.py "URL" "my_recording"

# Batch download
python video_downloader.py --batch urls.txt
```

## Configuration

### Slack Webhook

Set your Slack webhook URL as an environment variable:
```bash
# Windows
set SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL

# Or pass as argument
python analyze_from_url.py "video.webm" "YOUR_WEBHOOK_URL"
```

### Custom yt-dlp Path

If yt-dlp is not in PATH, the tool checks:
- `C:\Users\eCommedations Inc\Loom Downloader\yt-dlp.exe`
- System PATH

## Output Files

- `downloads/` - Downloaded videos
- `frames/` - Extracted video frames
- `archive/` - Archived videos with metadata
- `ux_report_YYYYMMDD_HHMMSS.md` - Analysis reports

## Analysis Pipeline

1. **Download** (if URL provided)
   - Uses yt-dlp with aria2c for fast downloads
   - Saves to `downloads/` directory

2. **Frame Extraction**
   - Extracts 1 frame every 5 seconds
   - Saves to `frames/` directory

3. **Session Identification**
   - Analyzes progress bars and timestamps
   - Identifies separate user sessions

4. **Pain Point Detection**
   - Rage clicks (repeated clicks)
   - Form abandonment
   - Navigation failures

5. **Responsiveness Check**
   - Touch target sizes
   - Mobile layout issues
   - Overflow problems

6. **Report Generation**
   - Comprehensive markdown report
   - Success metrics
   - Priority recommendations

7. **Slack Notification**
   - Sends full report
   - Summary statistics
   - Progress updates for batch jobs

## Supported Platforms

- **Hotjar**: Screen recordings and session replays
- **Loom**: Shared video recordings
- **Any yt-dlp supported site**: YouTube, Vimeo, etc.
- **Local files**: .webm, .mp4, .avi, etc.

## Security Notes

- Never commit Slack webhook URLs to version control
- Use environment variables or pass webhooks as runtime arguments
- See `SECURITY_WARNING.md` for details

## Troubleshooting

### yt-dlp not found
- Install with `pip install yt-dlp`
- Or download executable to the Loom Downloader folder

### FFmpeg not found
- Install with `winget install ffmpeg`
- Or add FFmpeg to system PATH

### Download fails
- Check internet connection
- Try without aria2c (remove from path temporarily)
- Some sites may require authentication

### Slack notifications not working
- Verify webhook URL is correct
- Check network/firewall settings
- Test with `test_slack_response.py`

## Examples

### Quick Start
```bash
# Analyze a Loom video and send to Slack
python analyze_from_url.py "https://www.loom.com/share/abc123" "YOUR_WEBHOOK"
```

### Production Workflow
```bash
# 1. Create list of videos to analyze
echo https://www.loom.com/share/video1 > today_videos.txt
echo https://app.hotjar.com/recording2 >> today_videos.txt

# 2. Run batch analysis
python analyze_from_url.py --batch today_videos.txt

# 3. Reports are automatically sent to Slack
# 4. Check archive/ folder for downloaded videos
```

## Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

MIT License - See LICENSE file for details