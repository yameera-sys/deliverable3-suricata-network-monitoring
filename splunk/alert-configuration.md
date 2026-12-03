# Splunk Alert Configuration

## Alert Name
Suricata - High Severity Threat Detection

## Purpose
The alert monitors Suricata events indexed in Splunk and identifies high-severity security events.

## Data Source
- Index: `suricata`
- Source: `/var/log/suricata/eve.json`
- Sourcetype: `_json`

## Alert Conditions
- Detects Suricata alerts with severity 1 or 2.
- Trigger: Per-result.
- Expiration: 24 hours.
- Throttling: Disabled.
- Schedule: Every minute (`* * * * *`).

## Trigger Action
- Action: Webhook
- Method: HTTP POST
- Endpoint: `http://127.0.0.1:5000/webhook`

## Webhook Receiver
The Python webhook receiver is located at:

`webhook/splunk_webhook.py`

It receives JSON payloads from Splunk and records the events in a JSON Lines log file.

## Test Results
The alert was successfully tested using the custom Suricata ICMP sweep rule.

Test event:
- Signature: `LAB ICMP sweep`
- Source IP: `10.10.0.2`
- Destination IP: `10.10.0.3`
- Severity: `2`

The webhook received the alert payload and returned HTTP 200.

## Result
The integration successfully demonstrated Suricata event detection, Splunk alert generation and webhook notification.
