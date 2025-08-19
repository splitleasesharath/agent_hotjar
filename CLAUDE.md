# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Purpose

This workspace is used for analyzing user experience (UX) issues from screen recordings, primarily from Hotjar or similar tools. The repository contains video files, extracted frames, and analysis reports for the Split Lease marketplace platform.

## Streamlined Video Analysis Process

When asked to parse/scan a video, use the automated pipeline:

```bash
# Automatic analysis with Slack notification (PREFERRED METHOD)
python auto_analyze_video.py "video.webm"

# This single command will:
# 1. Extract frames at 5-second intervals
# 2. Identify separate sessions
# 3. Analyze pain points and rage clicks
# 4. Check responsiveness issues
# 5. Map user journey
# 6. Generate comprehensive report
# 7. Send everything to Slack automatically
```

The webhook URL is already configured in the script (passed via environment or hardcoded for this workspace only - never commit).

## Core Analysis Commands

### Video Processing
```bash
# Extract frames from video at different intervals
ffmpeg -i "video.webm" -vf "fps=1/5" -fps_mode vfr frames/frame_%04d.png -y  # 1 frame every 5 seconds
ffmpeg -i "video.webm" -vf "fps=1/8" -fps_mode vfr frames/frame_%04d.png -y  # 1 frame every 8 seconds
ffmpeg -i "video.webm" -vf "fps=1/30" -fps_mode vfr frames/frame_%04d.png -y # 1 frame every 30 seconds

# Extract audio from video (if needed)
ffmpeg -i "video.webm" -vn -acodec pcm_s16le -ar 16000 -ac 1 audio_output.wav -y

# Count extracted frames
ls frames/*.png | wc -l

# Clear frames directory before new extraction
rm -rf frames/* || del /Q frames\*
```

### Frame Analysis Approach
When analyzing frames:
1. Check progress bar at bottom of frames to identify session boundaries
2. Look for orange cursor annotations indicating user interactions/frustrations
3. Note timestamps visible in video player (e.g., "35:27 / 70:02")
4. Identify rage clicks (repeated clicks in same area)
5. Track URL changes in browser address bar

## Project Structure

```
/
├── frames/                     # Extracted video frames (frame_XXXX.png)
├── *.webm                     # Source video files
├── audio_output.wav           # Extracted audio (if applicable)
├── multi_session_ux_analysis.md     # Comprehensive multi-session analysis
├── ux_analysis_report.md            # Single session UX analysis
├── user_journey_transcript.md       # User journey documentation
├── responsiveness_errors_detailed.md # Responsive design issues with URLs
└── video_analysis_transcript.txt    # Initial video content analysis
```

## Analysis Workflow

### Session Identification
Videos may contain multiple user sessions. Identify them by:
- Changes in total video duration shown in progress bar
- Progress bar resetting to beginning
- Different colored segments in timeline
- Frame number to timestamp conversion: Frame # × 5 seconds (for 1fps/5s extraction)

### Pain Point Documentation Format
When documenting issues, always include:
- **Hotjar Recording ID** (if available)
- **Timestamp** (exact time in format MM:SS or HH:MM:SS)
- **Frame numbers** (e.g., Frames 150-175)
- **Page URL** from browser address bar
- **Session progress** (e.g., "35:27 / 70:02")
- **Issue description** with specific UI elements affected
- **User behavior** (rage clicks, hesitation, abandonment)

### Key Metrics to Track
- Time to first friction point
- Rage click events (count and location)
- Form abandonment points
- Session success/failure rate
- Time spent on problematic sections

## Platform-Specific Context

The recordings analyze the Split Lease platform (www.split.lease), a marketplace for flexible short-term rentals. Common pages include:
- `/simulation-guest-proposals-mobile-dev2` - Mobile simulation view
- `/rental-application` - Application forms
- `/search` - Property search with filters
- `/account-profile` - User profile management
- `/view-split-lease/[property-id]` - Individual property pages

## Responsiveness Analysis Focus

When analyzing responsiveness issues:
- Check touch target sizes (minimum 44px)
- Look for horizontal scrolling indicators
- Note modal/popup overflow issues
- Identify text truncation or overlap
- Check form field sizing on mobile views
- Document filter/dropdown display problems

## Report Generation

Reports should include:
- Executive summary with success rate
- Session-by-session breakdown
- Critical blockers (P0) vs high (P1) vs medium (P2) priority issues
- Specific timestamps and frame references
- Both Hotjar recording references and actual page URLs
- Actionable recommendations with priority levels
- Impact metrics (user impact %, revenue risk)

## Slack Integration

### ⚠️ SECURITY CRITICAL
**NEVER hardcode or commit Slack webhook URLs to version control!** Always pass as command-line arguments or use environment variables.

### Sending Reports to Slack
```bash
# Send existing reports (pass webhook as argument - NEVER hardcode)
python send_to_slack.py "WEBHOOK_URL"

# Analyze video and auto-send to Slack
python analyze_and_notify.py "WEBHOOK_URL" "video.webm"
```

### Security Best Practices
- Webhook URLs are SECRETS - treat them like passwords
- Use `.gitignore` to exclude any files with webhooks
- Pass webhooks as runtime arguments only
- If a webhook is exposed, regenerate it immediately in Slack
- See `SECURITY_WARNING.md` for detailed security guidelines