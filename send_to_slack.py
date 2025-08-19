#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Send UX Analysis Reports to Slack
This script sends the generated analysis reports to a Slack webhook.
"""

import json
import requests
import sys
import os
import io
from datetime import datetime

# Set stdout to handle UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def send_to_slack(webhook_url, report_content, report_type="UX Analysis Report"):
    """
    Send a formatted report to Slack via webhook
    
    Args:
        webhook_url: Slack webhook URL
        report_content: The report content (markdown or text)
        report_type: Type of report being sent
    """
    
    # Split large reports into chunks if needed (Slack has a 3000 char limit per block)
    max_chunk_size = 2900
    chunks = []
    
    if len(report_content) > max_chunk_size:
        # Split by sections (looking for headers)
        sections = report_content.split('\n## ')
        current_chunk = ""
        
        for section in sections:
            if len(current_chunk) + len(section) < max_chunk_size:
                current_chunk += '\n## ' + section if current_chunk else section
            else:
                if current_chunk:
                    chunks.append(current_chunk)
                current_chunk = '## ' + section if section != sections[0] else section
        
        if current_chunk:
            chunks.append(current_chunk)
    else:
        chunks = [report_content]
    
    # Create Slack message blocks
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
            "type": "context",
            "elements": [
                {
                    "type": "mrkdwn",
                    "text": f"*Generated:* {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                }
            ]
        },
        {
            "type": "divider"
        }
    ]
    
    # Add report content chunks
    for i, chunk in enumerate(chunks):
        # Convert markdown headers to Slack formatting
        formatted_chunk = chunk.replace('### ', '*')
        formatted_chunk = formatted_chunk.replace('## ', '*')
        formatted_chunk = formatted_chunk.replace('# ', '*')
        
        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": formatted_chunk[:3000]  # Ensure we don't exceed limit
            }
        })
        
        # Add divider between chunks
        if i < len(chunks) - 1:
            blocks.append({"type": "divider"})
    
    # Add summary statistics if found in report
    if "Success Rate" in report_content or "Critical Issues" in report_content:
        blocks.append({"type": "divider"})
        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": "📊 *Key Metrics Available in Full Report*"
            }
        })
    
    # Prepare the payload
    payload = {
        "blocks": blocks,
        "text": f"{report_type} - Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}",  # Fallback text
    }
    
    # Send to Slack
    try:
        response = requests.post(
            webhook_url,
            data=json.dumps(payload),
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            print(f"[SUCCESS] Successfully sent {report_type} to Slack")
            return True
        else:
            print(f"[ERROR] Failed to send to Slack: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"[ERROR] Error sending to Slack: {str(e)}")
        return False


def send_multiple_reports(webhook_url, report_files):
    """
    Send multiple report files to Slack
    
    Args:
        webhook_url: Slack webhook URL
        report_files: List of report file paths
    """
    
    for report_file in report_files:
        if os.path.exists(report_file):
            try:
                with open(report_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Determine report type from filename
                if 'multi_session' in report_file:
                    report_type = "Multi-Session UX Analysis"
                elif 'responsiveness' in report_file:
                    report_type = "Responsiveness Errors Report"
                elif 'journey' in report_file:
                    report_type = "User Journey Transcript"
                else:
                    report_type = "UX Analysis Report"
                
                # Send first 10000 characters (to avoid overwhelming Slack)
                truncated_content = content[:10000]
                if len(content) > 10000:
                    truncated_content += "\n\n... *[Report truncated - see full report file for complete analysis]*"
                
                send_to_slack(webhook_url, truncated_content, report_type)
                
            except Exception as e:
                print(f"Error reading {report_file}: {str(e)}")
        else:
            print(f"File not found: {report_file}")


def create_summary_message(webhook_url, video_name, session_count, total_issues, success_rate):
    """
    Send a summary message about the analysis
    
    Args:
        webhook_url: Slack webhook URL
        video_name: Name of the analyzed video
        session_count: Number of sessions analyzed
        total_issues: Total issues found
        success_rate: Overall success rate percentage
    """
    
    # Determine severity emoji based on success rate
    if success_rate >= 75:
        severity_emoji = "✅"
        severity_text = "Good"
    elif success_rate >= 50:
        severity_emoji = "⚠️"
        severity_text = "Needs Improvement"
    else:
        severity_emoji = "🚨"
        severity_text = "Critical Issues"
    
    blocks = [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": f"{severity_emoji} Video Analysis Complete",
                "emoji": True
            }
        },
        {
            "type": "section",
            "fields": [
                {
                    "type": "mrkdwn",
                    "text": f"*Video:*\n{video_name}"
                },
                {
                    "type": "mrkdwn",
                    "text": f"*Status:*\n{severity_text}"
                },
                {
                    "type": "mrkdwn",
                    "text": f"*Sessions Analyzed:*\n{session_count}"
                },
                {
                    "type": "mrkdwn",
                    "text": f"*Total Issues:*\n{total_issues}"
                },
                {
                    "type": "mrkdwn",
                    "text": f"*Success Rate:*\n{success_rate}%"
                },
                {
                    "type": "mrkdwn",
                    "text": f"*Timestamp:*\n{datetime.now().strftime('%Y-%m-%d %H:%M')}"
                }
            ]
        },
        {
            "type": "divider"
        }
    ]
    
    payload = {
        "blocks": blocks,
        "text": f"Video Analysis Complete: {video_name} - {severity_text}"
    }
    
    try:
        response = requests.post(
            webhook_url,
            data=json.dumps(payload),
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            print("[SUCCESS] Summary sent to Slack")
        else:
            print(f"[ERROR] Failed to send summary: {response.status_code}")
            
    except Exception as e:
        print(f"[ERROR] Error sending summary: {str(e)}")


if __name__ == "__main__":
    # Example usage
    # Replace with your actual Slack webhook URL
    WEBHOOK_URL = "YOUR_SLACK_WEBHOOK_URL_HERE"
    
    # Example: Send all reports
    report_files = [
        "multi_session_ux_analysis.md",
        "ux_analysis_report.md",
        "responsiveness_errors_detailed.md",
        "user_journey_transcript.md"
    ]
    
    if len(sys.argv) > 1:
        WEBHOOK_URL = sys.argv[1]
    
    if WEBHOOK_URL == "YOUR_SLACK_WEBHOOK_URL_HERE":
        print("[WARNING] Please set your Slack webhook URL in the script or pass it as an argument")
        sys.exit(1)
    
    # Send reports
    send_multiple_reports(WEBHOOK_URL, report_files)
    
    # Send summary (example values - replace with actual metrics)
    create_summary_message(
        WEBHOOK_URL,
        video_name="Hotjar Recording 574045630B1",
        session_count=6,
        total_issues=23,
        success_rate=41.7
    )