#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Enhanced Video Analysis with URL Support
Downloads videos from URLs and analyzes them automatically
"""

import os
import sys
import json
import shutil
import tempfile
from pathlib import Path
from datetime import datetime
import io

# Set stdout to handle UTF-8 (commented out due to import issue)
# sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Import our modules
sys.path.insert(0, str(Path(__file__).parent))
from video_downloader import VideoDownloader
from auto_analyze_video import ComprehensiveVideoAnalyzer

class URLVideoAnalyzer:
    def __init__(self, webhook_url=None):
        """Initialize URL video analyzer"""
        self.webhook_url = webhook_url or os.environ.get('SLACK_WEBHOOK_URL')
        self.downloader = VideoDownloader(output_dir="downloads")
        self.temp_dir = Path("temp_analysis")
        self.temp_dir.mkdir(exist_ok=True)
    
    def analyze_from_url(self, url_or_path):
        """
        Analyze video from URL or local file path
        
        Args:
            url_or_path: URL to download from or local file path
        
        Returns:
            Boolean success status
        """
        print(f"\n{'='*60}")
        print(f"VIDEO ANALYSIS FROM URL/PATH")
        print(f"{'='*60}\n")
        
        # Determine if input is URL or local file
        is_url = url_or_path.startswith(('http://', 'https://', 'www.'))
        
        if is_url:
            print(f"Downloading video from URL...")
            print(f"   URL: {url_or_path}")
            
            try:
                # Get video info first
                info = self.downloader.get_video_info(url_or_path)
                if info:
                    print(f"   Title: {info['title']}")
                    print(f"   Duration: {info['duration']}s ({info['duration']//60}:{info['duration']%60:02d})")
                    print(f"   Uploader: {info['uploader']}")
                
                # Download video
                video_path = self.downloader.download(url_or_path)
                print(f"\nDownload complete: {video_path}")
                
                # Send download notification to Slack
                if self.webhook_url:
                    self._notify_slack(f"Downloaded video: {info['title'] if info else url_or_path}")
                
            except Exception as e:
                print(f"\nDownload failed: {e}")
                if self.webhook_url:
                    self._notify_slack(f"Failed to download: {url_or_path}\nError: {e}")
                return False
        
        else:
            # Local file
            video_path = Path(url_or_path)
            if not video_path.exists():
                print(f"File not found: {video_path}")
                return False
            
            print(f"Using local file: {video_path}")
        
        # Now analyze the video
        print(f"\n{'='*60}")
        print(f"🎬 Starting video analysis...")
        print(f"{'='*60}\n")
        
        try:
            analyzer = ComprehensiveVideoAnalyzer(video_path, self.webhook_url)
            success = analyzer.run_full_analysis()
            
            if success and is_url:
                # Archive the downloaded video
                self._archive_video(video_path, url_or_path)
            
            return success
            
        except Exception as e:
            print(f"\nAnalysis failed: {e}")
            if self.webhook_url:
                self._notify_slack(f"Analysis failed for {video_path.name}\nError: {e}")
            return False
    
    def analyze_batch_urls(self, urls_file):
        """
        Analyze multiple videos from a file containing URLs
        
        Args:
            urls_file: Path to file containing URLs (one per line)
        
        Returns:
            Dictionary with results
        """
        if not os.path.exists(urls_file):
            print(f"URLs file not found: {urls_file}")
            return None
        
        with open(urls_file, 'r') as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        
        print(f"\n{'='*60}")
        print(f"BATCH VIDEO ANALYSIS")
        print(f"{'='*60}")
        print(f"Found {len(urls)} URLs to process\n")
        
        results = {
            "total": len(urls),
            "successful": [],
            "failed": [],
            "start_time": datetime.now()
        }
        
        for i, url in enumerate(urls, 1):
            print(f"\n[{i}/{len(urls)}] Processing: {url}")
            print("="*40)
            
            success = self.analyze_from_url(url)
            
            if success:
                results["successful"].append(url)
            else:
                results["failed"].append(url)
            
            # Progress notification
            if self.webhook_url and i % 3 == 0:  # Every 3 videos
                self._send_progress_update(i, len(urls), results)
        
        # Final summary
        results["end_time"] = datetime.now()
        results["duration"] = str(results["end_time"] - results["start_time"])
        
        self._print_batch_summary(results)
        
        if self.webhook_url:
            self._send_batch_summary_to_slack(results)
        
        return results
    
    def _archive_video(self, video_path, source_url):
        """Archive downloaded video with metadata"""
        archive_dir = Path("archive") / datetime.now().strftime("%Y%m%d")
        archive_dir.mkdir(parents=True, exist_ok=True)
        
        # Create metadata file
        metadata = {
            "source_url": source_url,
            "download_time": datetime.now().isoformat(),
            "original_filename": video_path.name,
            "file_size": video_path.stat().st_size
        }
        
        # Save metadata
        metadata_file = archive_dir / f"{video_path.stem}_metadata.json"
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        # Move video to archive
        archive_video = archive_dir / video_path.name
        shutil.move(str(video_path), str(archive_video))
        
        print(f"📦 Archived to: {archive_video}")
    
    def _notify_slack(self, message):
        """Send a simple notification to Slack"""
        try:
            import requests
            payload = {"text": message}
            requests.post(self.webhook_url, json=payload)
        except:
            pass
    
    def _send_progress_update(self, current, total, results):
        """Send progress update to Slack"""
        progress_pct = (current / total) * 100
        message = f"""📊 *Batch Analysis Progress*
        
Progress: {current}/{total} ({progress_pct:.0f}%)
✅ Successful: {len(results['successful'])}
❌ Failed: {len(results['failed'])}
⏱️ Running for: {datetime.now() - results['start_time']}"""
        
        self._notify_slack(message)
    
    def _print_batch_summary(self, results):
        """Print batch processing summary"""
        print(f"\n{'='*60}")
        print(f"BATCH ANALYSIS SUMMARY")
        print(f"{'='*60}")
        print(f"Total Videos: {results['total']}")
        print(f"✅ Successful: {len(results['successful'])}")
        print(f"Failed: {len(results['failed'])}")
        print(f"Duration: {results['duration']}")
        
        if results['failed']:
            print(f"\nFailed URLs:")
            for url in results['failed']:
                print(f"  - {url}")
        
        print(f"{'='*60}\n")
    
    def _send_batch_summary_to_slack(self, results):
        """Send batch summary to Slack"""
        success_rate = (len(results['successful']) / results['total'] * 100) if results['total'] > 0 else 0
        
        message = f"""🏁 *Batch Video Analysis Complete*
        
*Total Videos*: {results['total']}
*Success Rate*: {success_rate:.1f}%
✅ *Successful*: {len(results['successful'])}
❌ *Failed*: {len(results['failed'])}
⏱️ *Duration*: {results['duration']}"""
        
        if results['failed']:
            message += "\n\n*Failed URLs:*\n"
            for url in results['failed'][:5]:  # Show first 5
                message += f"• {url}\n"
            
            if len(results['failed']) > 5:
                message += f"... and {len(results['failed']) - 5} more"
        
        self._notify_slack(message)


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("""Usage: 
  python analyze_from_url.py <url_or_path> [webhook_url]
  python analyze_from_url.py --batch <urls_file> [webhook_url]
  
Examples:
  python analyze_from_url.py https://www.loom.com/share/abc123
  python analyze_from_url.py https://app.hotjar.com/...
  python analyze_from_url.py video.webm
  python analyze_from_url.py --batch urls.txt
  
Environment Variables:
  SLACK_WEBHOOK_URL - Set this to avoid passing webhook as argument""")
        sys.exit(1)
    
    # Get webhook URL
    webhook = None
    if len(sys.argv) > 2 and not sys.argv[2].startswith('--'):
        webhook = sys.argv[2]
    elif len(sys.argv) > 3:
        webhook = sys.argv[3]
    
    analyzer = URLVideoAnalyzer(webhook)
    
    # Check for batch mode
    if sys.argv[1] == "--batch":
        if len(sys.argv) < 3:
            print("Error: Please provide a file with URLs for batch mode")
            sys.exit(1)
        
        urls_file = sys.argv[2]
        results = analyzer.analyze_batch_urls(urls_file)
        
        if results:
            success_rate = len(results['successful']) / results['total'] if results['total'] > 0 else 0
            sys.exit(0 if success_rate >= 0.5 else 1)
    
    else:
        # Single URL/file mode
        url_or_path = sys.argv[1]
        success = analyzer.analyze_from_url(url_or_path)
        sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()