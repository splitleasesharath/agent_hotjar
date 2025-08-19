#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Slack Webhook Response
This script sends a test message to Slack and displays the full response
"""

import json
import requests
import sys
import io
from datetime import datetime

# Set stdout to handle UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def test_slack_webhook(webhook_url):
    """
    Send a test message to Slack and display the full response
    """
    
    print("\n" + "="*60)
    print("TESTING SLACK WEBHOOK RESPONSE")
    print("="*60 + "\n")
    
    # Create a test message
    test_message = {
        "text": f"Test message sent at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "blocks": [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": "🧪 Webhook Response Test",
                    "emoji": True
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Purpose*: Testing webhook response details\n*Timestamp*: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                }
            }
        ]
    }
    
    print("📤 Sending test message to Slack...")
    print(f"Webhook URL: {webhook_url[:50]}...")
    print("\nPayload being sent:")
    print(json.dumps(test_message, indent=2)[:500] + "...\n")
    
    try:
        # Send the request
        response = requests.post(
            webhook_url,
            data=json.dumps(test_message),
            headers={'Content-Type': 'application/json'}
        )
        
        print("📥 Response Received:")
        print("-" * 40)
        
        # Display all response details
        print(f"Status Code: {response.status_code}")
        print(f"Status Text: {response.reason}")
        
        print("\nResponse Headers:")
        for key, value in response.headers.items():
            print(f"  {key}: {value}")
        
        print("\nResponse Body:")
        print(f"  Raw Text: '{response.text}'")
        
        # Try to parse as JSON if possible
        try:
            response_json = response.json()
            print(f"  JSON Content: {json.dumps(response_json, indent=2)}")
        except:
            print("  (Response is not JSON)")
        
        print("\nResponse Details:")
        print(f"  Encoding: {response.encoding}")
        print(f"  Elapsed Time: {response.elapsed.total_seconds()} seconds")
        print(f"  URL: {response.url}")
        
        # Check if successful
        if response.status_code == 200:
            print("\n✅ SUCCESS: Message sent successfully")
            print("\n⚠️  NOTE: Incoming webhooks typically return 'ok' and do NOT return thread_ts")
            print("    Thread timestamps are only available with Web API, not webhooks")
        else:
            print(f"\n❌ ERROR: Failed with status {response.status_code}")
        
        return response
        
    except Exception as e:
        print(f"\n❌ Exception occurred: {str(e)}")
        print(f"    Type: {type(e).__name__}")
        return None


def test_multiple_messages(webhook_url):
    """
    Send multiple messages to test threading behavior
    """
    print("\n" + "="*60)
    print("TESTING MULTIPLE MESSAGES")
    print("="*60 + "\n")
    
    responses = []
    
    # Send 3 messages
    for i in range(3):
        print(f"\n--- Message {i+1} ---")
        
        message = {
            "text": f"Message {i+1} of 3 - Testing threading",
            "mrkdwn": True
        }
        
        try:
            response = requests.post(
                webhook_url,
                data=json.dumps(message),
                headers={'Content-Type': 'application/json'}
            )
            
            responses.append({
                "message_num": i+1,
                "status_code": response.status_code,
                "response_text": response.text,
                "headers": dict(response.headers)
            })
            
            print(f"Status: {response.status_code}")
            print(f"Response: '{response.text}'")
            
        except Exception as e:
            print(f"Error: {str(e)}")
    
    # Summary
    print("\n" + "="*40)
    print("SUMMARY OF ALL RESPONSES:")
    print("="*40)
    
    for resp in responses:
        print(f"\nMessage {resp['message_num']}:")
        print(f"  Status: {resp['status_code']}")
        print(f"  Body: {resp['response_text']}")
        print(f"  X-Slack-Req-Id: {resp['headers'].get('x-slack-req-id', 'Not found')}")
    
    print("\n📝 IMPORTANT NOTES:")
    print("1. Incoming Webhooks do NOT support threading")
    print("2. Webhooks always return 'ok' with no thread_ts")
    print("3. For threading, you need to use Slack Web API with a Bot Token")
    print("4. Web API endpoints return thread_ts which can be used for replies")


if __name__ == "__main__":
    # Pass webhook URL as argument
    if len(sys.argv) < 2:
        print("Usage: python test_slack_response.py YOUR_WEBHOOK_URL")
        print("\nThis script requires a Slack webhook URL as an argument.")
        sys.exit(1)
    
    WEBHOOK_URL = sys.argv[1]
    
    # Run tests
    print("\n🧪 TEST 1: Single Message Response Details")
    test_slack_webhook(WEBHOOK_URL)
    
    print("\n\n🧪 TEST 2: Multiple Messages")
    test_multiple_messages(WEBHOOK_URL)
    
    print("\n" + "="*60)
    print("📚 CONCLUSION:")
    print("="*60)
    print("""
Incoming Webhooks (like yours) have limitations:
- They only return 'ok' on success
- They do NOT return message timestamps
- They do NOT return thread_ts
- They cannot create or reply to threads

If you need threading capabilities, you would need to:
1. Create a Slack App with Bot Token
2. Use the Web API (chat.postMessage) instead of webhooks
3. Store the returned thread_ts for replies

Your current webhook is perfect for notifications but
cannot support threaded conversations.
""")