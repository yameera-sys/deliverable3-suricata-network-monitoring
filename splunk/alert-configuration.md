# Splunk Alert Configuration

## 1. High-Severity Threat Alert

**Alert name:** Suricata - High Severity Threat Detection

**Data source:**
- Index: `suricata`
- Source: `/var/log/suricata/eve.json`
- Sourcetype: `_json`

**Alert conditions:**
- Suricata alert severity 1 or 2.
- Alert type: Real-time.
- Trigger: Per-result.
- Expiration: 24 hours.
- Throttling: Disabled.

**Trigger action:**
- Action: Webhook.
- Method: HTTP POST.
- Endpoint: `http://127.0.0.1:5000/webhook`.

## 2. ICMP Multi-Destination Correlation

Suricata generates individual ICMP candidate alerts using SID `1000010`. Splunk performs the multi-destination correlation.

The detection identifies a source generating ICMP alerts to at least three distinct destination IP addresses within five seconds.

```spl
index=suricata event_type=alert earliest=-60m
| spath path=alert.signature_id output=sid
| where sid=1000010
| sort 0 _time
| streamstats time_window=5s dc(dest_ip) as unique_destinations values(dest_ip) as destinations by src_ip
| where unique_destinations >= 3
| sort 0 - _time
| dedup src_ip
| eval detection="ICMP multi-host sweep"
| table _time src_ip unique_destinations destinations detection
```

A low-rate single-destination ping test was used as a negative test. A multi-host ping test confirmed correlation across four destination addresses.

## 3. Live Ingestion Health Test

SID `1000011`, signature `LAB ICMP test`, is a separate smoke-test rule.

It verifies the event pipeline:

Packet → Suricata → eve.json → Splunk.

It is not a threat finding and is excluded from the multi-host threat correlation. It is displayed separately in the Live Ingestion Health dashboard panel.

## 4. Webhook Receiver

The Python receiver is located at:

`webhook/splunk_webhook.py`

It accepts JSON payloads from Splunk and writes received events to a JSON Lines log in the user's home directory.

Successful delivery was verified through:
- Receiver output showing the received payload.
- JSONL log containing the payload.
- Splunk internal logs showing HTTP 200 and successful webhook execution.

## 5. Evidence

Related screenshots are stored in `screenshots/`, including webhook delivery, ICMP correlation, negative testing, licensing and dashboard evidence.

## 6. Licensing Limitation

The Splunk Enterprise trial has a recorded expiry date. Alerting availability after trial expiry is limited. This project documents the limitation and does not depend on purchasing a paid licence.
