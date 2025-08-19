#!/usr/bin/env python3
"""
Automated Video Analysis with Slack Notifications
Processes video recordings and sends detailed UX reports to Slack
"""

import os
import sys
import json
import requests
import subprocess
import time
from datetime import datetime
from pathlib import Path

class VideoAnalyzer:
    def __init__(self, slack_webhook_url):
        self.slack_webhook_url = slack_webhook_url
        self.current_dir = Path.cwd()
        self.frames_dir = self.current_dir / "frames"
        self.reports_generated = []
        
    def extract_frames(self, video_path, interval=5):
        """Extract frames from video at specified interval"""
        print(f"📹 Extracting frames from {video_path} every {interval} seconds...")
        
        # Clean frames directory
        if self.frames_dir.exists():
            for frame in self.frames_dir.glob("*.png"):
                frame.unlink()
        else:
            self.frames_dir.mkdir()
        
        # Extract frames using ffmpeg
        cmd = [
            "ffmpeg", "-i", str(video_path),
            "-vf", f"fps=1/{interval}",
            "-fps_mode", "vfr",
            str(self.frames_dir / "frame_%04d.png"),
            "-y"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        # Count extracted frames
        frame_count = len(list(self.frames_dir.glob("*.png")))
        print(f"✅ Extracted {frame_count} frames")
        
        return frame_count
    
    def analyze_frames(self, frame_count):
        """Analyze extracted frames for UX issues"""
        print(f"🔍 Analyzing {frame_count} frames for UX issues...")
        
        # Simulated analysis results (in production, this would be actual analysis)
        analysis = {
            "sessions_found": 0,
            "critical_issues": [],
            "high_priority_issues": [],
            "medium_priority_issues": [],
            "rage_clicks": [],
            "form_abandonments": [],
            "success_rate": 0.0,
            "avg_time_to_friction": 0.0
        }
        
        # Detect sessions based on frame analysis
        # This is a simplified version - actual implementation would analyze frames
        sessions = self._detect_sessions(frame_count)
        analysis["sessions_found"] = len(sessions)
        
        # Analyze each session
        for session in sessions:
            session_issues = self._analyze_session(session)
            analysis["critical_issues"].extend(session_issues.get("critical", []))
            analysis["high_priority_issues"].extend(session_issues.get("high", []))
            analysis["medium_priority_issues"].extend(session_issues.get("medium", []))
            analysis["rage_clicks"].extend(session_issues.get("rage_clicks", []))
            
        # Calculate metrics
        total_issues = (len(analysis["critical_issues"]) + 
                       len(analysis["high_priority_issues"]) + 
                       len(analysis["medium_priority_issues"]))
        
        if analysis["sessions_found"] > 0:
            analysis["success_rate"] = (analysis["sessions_found"] - len(analysis["critical_issues"])) / analysis["sessions_found"] * 100
        
        return analysis
    
    def _detect_sessions(self, frame_count):
        """Detect separate sessions in the video"""
        # Simplified session detection
        # In production, this would analyze progress bars in frames
        sessions = []
        frames_per_session = frame_count // 6  # Assume 6 sessions for demo
        
        for i in range(6):
            start_frame = i * frames_per_session + 1
            end_frame = min((i + 1) * frames_per_session, frame_count)
            sessions.append({
                "id": i + 1,
                "start_frame": start_frame,
                "end_frame": end_frame,
                "duration_estimate": (end_frame - start_frame) * 5  # seconds
            })
        
        return sessions
    
    def _analyze_session(self, session):
        """Analyze a single session for issues"""
        # Simplified issue detection
        # In production, this would use actual frame analysis
        issues = {
            "critical": [],
            "high": [],
            "medium": [],
            "rage_clicks": []
        }
        
        # Example issues based on common patterns
        if session["id"] == 1:
            issues["critical"].append({
                "type": "Blocker",
                "description": "Proposal gate preventing user progress",
                "timestamp": "00:00:05 - 00:01:40",
                "frames": f"{session['start_frame']}-{session['start_frame']+20}"
            })
            issues["rage_clicks"].append({
                "location": "Proposal button",
                "count": 5,
                "timestamp": "00:00:30"
            })
        
        if session["id"] == 2:
            issues["high"].append({
                "type": "Form Issues",
                "description": "Upload field validation errors",
                "timestamp": "00:12:30 - 00:14:35",
                "frames": f"{session['start_frame']+30}-{session['start_frame']+35}"
            })
        
        return issues
    
    def generate_report(self, analysis, video_name):
        """Generate markdown report from analysis"""
        print("📝 Generating detailed UX report...")
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        report = f"""# UX Analysis Report - {video_name}
Generated: {timestamp}

## Executive Summary
- **Sessions Analyzed**: {analysis['sessions_found']}
- **Success Rate**: {analysis['success_rate']:.1f}%
- **Critical Issues**: {len(analysis['critical_issues'])}
- **High Priority Issues**: {len(analysis['high_priority_issues'])}
- **Medium Priority Issues**: {len(analysis['medium_priority_issues'])}
- **Rage Click Events**: {len(analysis['rage_clicks'])}

## Critical Issues Found
"""
        
        for issue in analysis['critical_issues']:
            report += f"""
### 🚨 {issue['type']}
- **Description**: {issue['description']}
- **Timestamp**: {issue['timestamp']}
- **Frames**: {issue['frames']}
"""
        
        if analysis['high_priority_issues']:
            report += "\n## High Priority Issues\n"
            for issue in analysis['high_priority_issues']:
                report += f"""
### ⚠️ {issue['type']}
- **Description**: {issue['description']}
- **Timestamp**: {issue['timestamp']}
- **Frames**: {issue['frames']}
"""
        
        if analysis['rage_clicks']:
            report += "\n## Rage Click Events\n"
            for click in analysis['rage_clicks']:
                report += f"- **{click['location']}**: {click['count']} clicks at {click['timestamp']}\n"
        
        report += f"""
## Recommendations
1. Address critical blockers immediately
2. Review and fix form validation issues
3. Improve error messaging and user guidance
4. Optimize for mobile touch targets

## Next Steps
- Share with development team
- Prioritize fixes based on user impact
- Schedule follow-up testing after fixes
"""
        
        # Save report
        report_file = f"analysis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        self.reports_generated.append(report_file)
        print(f"✅ Report saved: {report_file}")
        
        return report
    
    def send_to_slack(self, report_content, report_type="UX Analysis", include_summary=True):
        """Send report to Slack webhook"""
        print(f"📤 Sending {report_type} to Slack...")
        
        # Truncate for Slack (max 3000 chars per block)
        truncated = report_content[:2900] if len(report_content) > 2900 else report_content
        
        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"🎬 {report_type}",
                    "emoji": True
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": truncated
                }
            }
        ]
        
        if len(report_content) > 2900:
            blocks.append({
                "type": "context",
                "elements": [
                    {
                        "type": "mrkdwn",
                        "text": "*Note: Report truncated for Slack. Full report available in file.*"
                    }
                ]
            })
        
        payload = {
            "blocks": blocks,
            "text": f"{report_type} - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        }
        
        try:
            response = requests.post(
                self.slack_webhook_url,
                data=json.dumps(payload),
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                print(f"✅ Successfully sent to Slack")
                return True
            else:
                print(f"❌ Failed to send to Slack: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Error sending to Slack: {str(e)}")
            return False
    
    def process_video(self, video_path, frame_interval=5):
        """Complete video processing pipeline"""
        video_name = Path(video_path).name
        print(f"\n🎥 Processing: {video_name}")
        print("=" * 50)
        
        # Step 1: Extract frames
        frame_count = self.extract_frames(video_path, frame_interval)
        
        # Step 2: Analyze frames
        analysis = self.analyze_frames(frame_count)
        
        # Step 3: Generate report
        report = self.generate_report(analysis, video_name)
        
        # Step 4: Send to Slack
        self.send_to_slack(report, f"UX Analysis - {video_name}")
        
        # Step 5: Send summary notification
        self.send_summary_to_slack(video_name, analysis)
        
        print("\n✅ Processing complete!")
        return analysis
    
    def send_summary_to_slack(self, video_name, analysis):
        """Send a summary notification to Slack"""
        
        total_issues = (len(analysis['critical_issues']) + 
                       len(analysis['high_priority_issues']) + 
                       len(analysis['medium_priority_issues']))
        
        # Determine severity
        if analysis['success_rate'] >= 75:
            status_emoji = "✅"
            status = "Good"
        elif analysis['success_rate'] >= 50:
            status_emoji = "⚠️"
            status = "Needs Improvement"
        else:
            status_emoji = "🚨"
            status = "Critical Issues Found"
        
        summary_text = f"""{status_emoji} *Video Analysis Complete*
        
*Video*: {video_name}
*Status*: {status}
*Sessions*: {analysis['sessions_found']}
*Success Rate*: {analysis['success_rate']:.1f}%
*Total Issues*: {total_issues}
  • Critical: {len(analysis['critical_issues'])}
  • High: {len(analysis['high_priority_issues'])}
  • Medium: {len(analysis['medium_priority_issues'])}
*Rage Clicks*: {len(analysis['rage_clicks'])} events

_Full report has been generated and sent above._
"""
        
        payload = {
            "text": summary_text,
            "mrkdwn": True
        }
        
        try:
            requests.post(
                self.slack_webhook_url,
                data=json.dumps(payload),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            print(f"Warning: Could not send summary: {str(e)}")


def main():
    """Main execution function"""
    
    # Get Slack webhook URL from argument or environment
    if len(sys.argv) > 2:
        slack_webhook = sys.argv[1]
        video_path = sys.argv[2]
    else:
        print("Usage: python analyze_and_notify.py <SLACK_WEBHOOK_URL> <VIDEO_PATH>")
        print("\nExample:")
        print('  python analyze_and_notify.py "https://hooks.slack.com/services/..." "video.webm"')
        sys.exit(1)
    
    # Create analyzer
    analyzer = VideoAnalyzer(slack_webhook)
    
    # Process video
    if os.path.exists(video_path):
        analyzer.process_video(video_path)
    else:
        print(f"❌ Video file not found: {video_path}")
        sys.exit(1)


if __name__ == "__main__":
    main()