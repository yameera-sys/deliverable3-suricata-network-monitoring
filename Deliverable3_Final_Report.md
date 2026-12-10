# DELIVERABLE 3 – SURICATA NETWORK MONITORING
**Evidence commit:** `3960067`
**Earlier report-only commit:** `707780a`
**Latest HEAD:** `7a706c9`
**Original documentation commit:** `77886bd` — 3 December 2026, 2:41 PM PST
**Project:** Network Intrusion Detection and Alerting  
**Tools:** Suricata, Splunk Enterprise, Linux Network Namespaces, Python  
**Repository:** https://github.com/yameera-sys/deliverable3-suricata-network-monitoring

---

## 1. Introduction

This project involved implementing a network monitoring and intrusion detection environment using Suricata IDS and Splunk Enterprise.

The purpose was to monitor traffic between an attacker and victim, identify suspicious ICMP activity, generate security alerts, forward detected events to Splunk, and demonstrate automated notification through a Python webhook receiver.

## 2. Project Objectives

The objectives were to:

- Create an isolated attacker and victim network environment.
- Configure traffic mirroring on the victim network interface.
- Deploy Suricata to inspect mirrored network traffic.
- Develop and test a custom ICMP sweep detection rule.
- Forward Suricata EVE JSON events to Splunk.
- Create a Splunk dashboard for security event visualisation.
- Configure a high-severity alert and webhook integration.
- Document the network architecture and implementation.

## 3. Network Architecture and Implementation

The lab was configured using Linux network namespaces and virtual Ethernet interfaces.

The network components included:

| Component | Configuration |
|---|---|
| Attacker namespace | 10.10.0.2 |
| Victim namespace | 10.10.0.3 |
| Linux bridge | br0 |
| Monitoring interface | span-sensor |
| Traffic mirroring | Linux tc mirred |
| IDS | Suricata |

Traffic entering and leaving the victim interface was mirrored to the dedicated monitoring interface using `tc mirred`.

The monitoring interface was configured in promiscuous mode to allow Suricata to inspect the mirrored traffic.

The editable network topology diagram is included in the repository.

## 4. Suricata Configuration

Suricata was configured to monitor the mirrored traffic through `span-sensor`.

The victim network was included in the configured `$HOME_NET` variable.

The custom ICMP sweep detection rule was:

```text
alert icmp any any -> $HOME_NET any (msg:"LAB ICMP sweep candidate"; itype:8; classtype:attempted-recon; priority:2; sid:1000010; rev:2;)
```

SID 1000010 identifies individual ICMP echo requests directed at the victim network. Splunk performs the multi-host correlation by identifying traffic from one source to three or more distinct destinations within five seconds.

The configuration was tested successfully. Suricata loaded 52,996 rules with zero failed and zero skipped rules.

### Suricata configuration changes

The active AF_PACKET capture configuration uses `span-sensor`, with `threads: 1` added and `cluster-id` changed from `99` to `100`. The PF_RING configuration also had its `cluster-id` changed from `99` to `100`, although PF_RING is not the active capture method.

## 5. ICMP Sweep Detection Test

The detection test was generated from the attacker namespace using:

```bash
ip netns exec attacker ping -c 20 -i 0.2 10.10.0.3
```

The test generated 20 ICMP echo requests towards the victim.

The test was successful, and Suricata generated an alert with the following details:

| Field | Result |
|---|---|
| Signature | LAB ICMP sweep |
| Signature ID | 1000010 |
| Source IP | 10.10.0.2 |
| Destination IP | 10.10.0.3 |
| Protocol | ICMP |
| ICMP type | 8 |
| Severity | 2 |
| Interface | span-sensor |

This confirmed that Suricata successfully generated an individual ICMP candidate alert. The multi-host sweep decision is made by the Splunk correlation search, not by this individual Suricata rule.

### Multi-host correlation and negative test

The positive test sent ICMP traffic from `10.10.0.2` to four victim addresses: `10.10.0.3`, `10.10.0.4`, `10.10.0.5` and `10.10.0.6`. Splunk identified four distinct destinations within five seconds and triggered the multi-host correlation.

The negative test sent five ICMP requests to a single destination at one-second intervals. The correlation search returned no multi-host sweep result. This demonstrates that ordinary single-destination ping traffic does not meet the three-distinct-destination threshold.

SID `1000011` (`LAB ICMP test`) is used separately to verify live event ingestion and is excluded from the threat-alert panel.

### Other custom detection rules

- SID `1000001`: DNS query detection for `suricata.io`.
- SID `1000002`: HTTP User-Agent detection for `DELIVERABLE3-TEST`.
- SID `1000010`: Individual ICMP echo-request candidate detection.
- SID `1000011`: ICMP smoke test for ingestion health.

## 6. Splunk Integration

Suricata EVE JSON logs were configured for forwarding into Splunk Enterprise.

**Log source:** `/var/log/suricata/eve.json`

**Splunk index:** `suricata`

**Sourcetype:** `_json`

The input configuration was verified, and Splunk successfully indexed Suricata events.

A dashboard was created with four panels:

1. Live Ingestion Health – SID 1000011, showing the last successful smoke-test ingestion.
2. Latest Suricata IDS Alerts, excluding the smoke-test event.
3. Total Suricata Alerts.
4. Suricata Alert Activity Over Time.

The dashboard provides an ingestion health check and a separate view of security alerts.

The dashboard displayed 31 Suricata alert events on 2 December 2026. A Splunk search restricted to that date confirmed the breakdown: 25 events from SID 1000011 (`LAB ICMP test`), used for ingestion health verification, and 6 events from SID 1000010 (`LAB ICMP sweep`), used for ICMP detection testing. These were generated lab events, not 31 separate attacks. The Total Suricata Alerts panel included both signatures, while the Latest Suricata IDS Alerts panel excluded SID 1000011 to keep ingestion smoke tests separate from threat alerts.

## 7. Splunk Alert Configuration

A high-severity alert named **Suricata - High Severity Threat Detection** was configured.

The alert monitors Suricata events and identifies alerts with severity levels 1 and 2.

The configured alert settings included:

- Alert type: Real-time, as shown in the Splunk alert settings.
- Dispatch window: Real-time (`rt` to `rt`).
- Trigger condition: Per-result.
- Expiration: 24 hours.
- Throttling: Disabled.

The alert was configured with a webhook action using HTTP POST.

**Webhook endpoint:** `http://127.0.0.1:5000/webhook`

## 8. Python Webhook Integration

A Python webhook receiver was developed to receive alert notifications from Splunk.

The receiver is located in:

`webhook/splunk_webhook.py`

It accepts incoming JSON payloads, processes the received data and records events in a JSON Lines log file.

The integration was successfully tested using the custom ICMP sweep alert.

The webhook received the alert payload and returned HTTP 200, confirming successful communication between Splunk and the Python receiver.

## 9. Ingestion Investigation and Licensing

The duplicate-value investigation found one active monitor input for `/var/log/suricata/eve.json`, using the `suricata` index and `_json` sourcetype. The investigated alert events had matching event and unique-raw-event counts. The dashboard search was simplified to avoid redundant JSON field extraction. The findings point to duplicate field extraction in the search as the likely cause of the duplicate-looking values, rather than confirmed duplicate raw-event ingestion.

The Splunk installation was running an Enterprise Trial. The licensing evidence records its expiry date as 11 January 2027. After the trial expires, the project documents the alerting limitation of the Free license. No paid licence is assumed for continued operation.

The high-severity alert is configured as a real-time alert, with a real-time dispatch window. The separate ICMP multi-host correlation alert uses a scheduled search that runs every minute and examines the preceding minute.

## 10. Results and Evidence

The following activities were successfully completed:

- Created attacker and victim network namespaces.
- Configured the Linux bridge and virtual interfaces.
- Implemented ingress and egress traffic mirroring.
- Enabled promiscuous mode on the monitoring interface.
- Configured Suricata to monitor mirrored traffic.
- Created and tested the custom ICMP sweep rule.
- Forwarded EVE JSON events to Splunk.
- Created a Splunk monitoring dashboard.
- Configured a high-severity alert.
- Successfully tested the Python webhook integration.
- Created the network topology diagram.
- Uploaded the project configuration files to GitHub.

The screenshots and technical evidence are included in the project's `screenshots` directory.

## 11. Conclusion

The project successfully demonstrated an end-to-end network intrusion detection and alerting workflow.

Suricata monitored mirrored network traffic and detected the custom ICMP sweep activity. The resulting security events were forwarded to Splunk, where they were visualised through a dashboard and used to trigger a high-severity alert.

The webhook integration further demonstrated how detected security events can be passed to an external notification handler.

The project provided practical experience in network monitoring, intrusion detection, traffic analysis, SIEM integration and security alert automation.

## 12. Project Repository

GitHub repository:

https://github.com/yameera-sys/deliverable3-suricata-network-monitoring

The repository contains the Suricata configuration, custom detection rules, Splunk input configuration, Python webhook script, network topology diagram and project documentation.
