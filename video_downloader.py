#!/usr/bin/env python3
"""
Video Downloader Module
Downloads videos from URLs using yt-dlp with aria2c for faster downloads
"""

import os
import sys
import subprocess
import re
from pathlib import Path
from datetime import datetime
import json
import time

class VideoDownloader:
    def __init__(self, output_dir="downloads", yt_dlp_path=None):
        """
        Initialize the video downloader
        
        Args:
            output_dir: Directory to save downloaded videos
            yt_dlp_path: Custom path to yt-dlp executable
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Check for yt-dlp in custom path or system PATH
        if yt_dlp_path:
            self.yt_dlp_cmd = yt_dlp_path
        else:
            # Check common locations
            possible_paths = [
                r"C:\Users\eCommedations Inc\Loom Downloader\yt-dlp.exe",
                "yt-dlp",
                "yt-dlp.exe"
            ]
            
            for path in possible_paths:
                if self._command_exists(path):
                    self.yt_dlp_cmd = path
                    break
            else:
                raise FileNotFoundError("yt-dlp not found. Please install it or provide path.")
        
        # Check for aria2c
        self.aria2c_available = self._command_exists("aria2c") or \
                                self._command_exists(r"C:\Users\eCommedations Inc\Loom Downloader\aria2c.exe")
        
        if self.aria2c_available:
            print("aria2c found - will use for faster downloads")
        else:
            print("WARNING: aria2c not found - using default downloader")
    
    def _command_exists(self, command):
        """Check if a command exists"""
        try:
            subprocess.run([command, "--version"], 
                         capture_output=True, 
                         check=False,
                         timeout=5)
            return True
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False
    
    def _sanitize_filename(self, url):
        """Generate a safe filename from URL"""
        # Extract domain and path
        domain = re.search(r'https?://([^/]+)', url)
        domain_name = domain.group(1) if domain else "video"
        
        # Clean domain name
        domain_name = re.sub(r'[^\w\-_\.]', '_', domain_name)
        
        # Generate timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        return f"{domain_name}_{timestamp}"
    
    def download(self, url, filename=None, quality=None):
        """
        Download video from URL
        
        Args:
            url: Video URL to download
            filename: Optional custom filename (without extension)
            quality: Video quality (optional - let yt-dlp choose best by default)
        
        Returns:
            Path to downloaded video file
        """
        if not filename:
            filename = self._sanitize_filename(url)
        
        output_path = self.output_dir / filename
        
        # Build yt-dlp command
        cmd = [
            self.yt_dlp_cmd,
            "-o", f"{output_path}.%(ext)s",
            "--no-playlist",  # Don't download playlists
            "--no-check-certificate",  # Skip certificate check for corp proxies
            "--retries", "3",
            "--fragment-retries", "3",
            "--concurrent-fragments", "4"
        ]
        
        # Add quality selection if specified
        if quality:
            cmd.extend(["-f", quality])
        
        # Add aria2c if available
        if self.aria2c_available:
            aria2c_path = r"C:\Users\eCommedations Inc\Loom Downloader\aria2c.exe"
            if os.path.exists(aria2c_path):
                cmd.extend(["--downloader", aria2c_path])
            else:
                cmd.extend(["--downloader", "aria2c"])
            
            cmd.extend([
                "--downloader-args", "aria2c:'-x 16 -k 1M -j 16'"
            ])
        
        # Add progress bar
        cmd.append("--progress")
        
        # Add the URL
        cmd.append(url)
        
        print(f"Downloading from: {url}")
        print(f"Saving to: {output_path}.*")
        print(f"Command: {' '.join(cmd)}")
        
        try:
            # Run download
            result = subprocess.run(cmd, capture_output=False, text=True, check=True)
            
            # Find the actual downloaded file
            downloaded_files = list(self.output_dir.glob(f"{filename}.*"))
            if downloaded_files:
                downloaded_file = downloaded_files[0]
                print(f"Downloaded successfully: {downloaded_file}")
                return downloaded_file
            else:
                raise FileNotFoundError(f"Downloaded file not found: {filename}.*")
                
        except subprocess.CalledProcessError as e:
            print(f"Download failed: {e}")
            raise
        except Exception as e:
            print(f"Error: {e}")
            raise
    
    def get_video_info(self, url):
        """Get video metadata without downloading"""
        cmd = [
            self.yt_dlp_cmd,
            "--dump-json",
            "--no-playlist",
            url
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            info = json.loads(result.stdout)
            
            return {
                "title": info.get("title", "Unknown"),
                "duration": info.get("duration", 0),
                "uploader": info.get("uploader", "Unknown"),
                "upload_date": info.get("upload_date", "Unknown"),
                "description": info.get("description", ""),
                "formats": [f"{fmt.get('format_id', 'unknown')} - {fmt.get('resolution', 'unknown')}" 
                           for fmt in info.get("formats", [])][:5]  # Top 5 formats
            }
        except Exception as e:
            print(f"Could not get video info: {e}")
            return None
    
    def download_batch(self, urls, slack_webhook=None):
        """
        Download multiple videos from a list of URLs
        
        Args:
            urls: List of video URLs
            slack_webhook: Optional Slack webhook for notifications
        
        Returns:
            List of downloaded file paths
        """
        downloaded_files = []
        failed_downloads = []
        
        for i, url in enumerate(urls, 1):
            print(f"\n[{i}/{len(urls)}] Processing: {url}")
            
            try:
                # Get video info first
                info = self.get_video_info(url)
                if info:
                    print(f"  Title: {info['title']}")
                    print(f"  Duration: {info['duration']}s")
                
                # Download video
                downloaded_file = self.download(url)
                downloaded_files.append(downloaded_file)
                
                # Send Slack notification if webhook provided
                if slack_webhook:
                    self._send_slack_notification(
                        slack_webhook,
                        f"Downloaded video {i}/{len(urls)}: {info['title'] if info else url}"
                    )
                
            except Exception as e:
                print(f"  Failed to download: {e}")
                failed_downloads.append((url, str(e)))
                
                if slack_webhook:
                    self._send_slack_notification(
                        slack_webhook,
                        f"Failed to download video {i}/{len(urls)}: {url}\nError: {e}"
                    )
        
        # Summary
        print(f"\n{'='*60}")
        print(f"Download Summary:")
        print(f"  Successful: {len(downloaded_files)}/{len(urls)}")
        print(f"  Failed: {len(failed_downloads)}/{len(urls)}")
        
        if failed_downloads:
            print(f"\nFailed downloads:")
            for url, error in failed_downloads:
                print(f"  - {url}: {error}")
        
        return downloaded_files
    
    def _send_slack_notification(self, webhook, message):
        """Send a notification to Slack"""
        try:
            import requests
            response = requests.post(webhook, json={"text": message})
            response.raise_for_status()
        except Exception as e:
            print(f"Could not send Slack notification: {e}")


def main():
    """Main function for command-line usage"""
    if len(sys.argv) < 2:
        print("Usage: python video_downloader.py <url> [output_filename]")
        print("       python video_downloader.py --batch <urls_file>")
        print("\nExamples:")
        print("  python video_downloader.py https://www.loom.com/share/abc123")
        print("  python video_downloader.py https://app.hotjar.com/... my_recording")
        print("  python video_downloader.py --batch urls.txt")
        sys.exit(1)
    
    downloader = VideoDownloader()
    
    if sys.argv[1] == "--batch":
        # Batch mode
        if len(sys.argv) < 3:
            print("Error: Please provide a file with URLs")
            sys.exit(1)
        
        urls_file = sys.argv[2]
        if not os.path.exists(urls_file):
            print(f"Error: File not found: {urls_file}")
            sys.exit(1)
        
        with open(urls_file, 'r') as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        
        print(f"Found {len(urls)} URLs to download")
        downloaded = downloader.download_batch(urls)
        
        print(f"\nDownloaded files:")
        for file in downloaded:
            print(f"  - {file}")
    
    else:
        # Single URL mode
        url = sys.argv[1]
        filename = sys.argv[2] if len(sys.argv) > 2 else None
        
        try:
            # Get video info
            info = downloader.get_video_info(url)
            if info:
                print(f"Video: {info['title']}")
                print(f"Duration: {info['duration']}s")
            
            # Download
            downloaded_file = downloader.download(url, filename)
            print(f"\nSuccess! Downloaded to: {downloaded_file}")
            
        except Exception as e:
            print(f"\nDownload failed: {e}")
            sys.exit(1)


if __name__ == "__main__":
    main()