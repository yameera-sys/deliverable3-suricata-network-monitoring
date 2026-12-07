# DELIVERABLE 3 – SURICATA NETWORK MONITORING
**Final Commit:** `77886bd`
**Commit Date:** 3 December 2026, 2:41 PM PST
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
alert icmp any any -> $HOME_NET any (msg:"LAB ICMP sweep"; itype:8; threshold:type threshold, track by_src, count 10, seconds 5; priority:2; sid:1000010; rev:1;)
```

The rule identifies ICMP echo requests when a source sends 10 requests within a five-second period.

The configuration was tested successfully. Suricata loaded 52,995 rules with zero failed and zero skipped rules.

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

This confirmed that Suricata successfully detected the configured ICMP sweep activity.

## 6. Splunk Integration

Suricata EVE JSON logs were configured for forwarding into Splunk Enterprise.

**Log source:** `/var/log/suricata/eve.json`

**Splunk index:** `suricata`

**Sourcetype:** `_json`

The input configuration was verified, and Splunk successfully indexed Suricata events.

A dashboard was created with three visualisation panels:

1. Latest Suricata IDS Alerts.
2. Total Suricata Alerts.
3. Suricata Alert Activity Over Time.

The dashboard provides a visual overview of detected security events.

## 7. Splunk Alert Configuration

A high-severity alert named **Suricata - High Severity Threat Detection** was configured.

The alert monitors Suricata events and identifies alerts with severity levels 1 and 2.

The configured alert settings included:

- Trigger condition: Per-result.
- Schedule: Every minute.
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

## 9. Results and Evidence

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

## 10. Conclusion

The project successfully demonstrated an end-to-end network intrusion detection and alerting workflow.

Suricata monitored mirrored network traffic and detected the custom ICMP sweep activity. The resulting security events were forwarded to Splunk, where they were visualised through a dashboard and used to trigger a high-severity alert.

The webhook integration further demonstrated how detected security events can be passed to an external notification handler.

The project provided practical experience in network monitoring, intrusion detection, traffic analysis, SIEM integration and security alert automation.

## 11. Project Repository

GitHub repository:

https://github.com/yameera-sys/deliverable3-suricata-network-monitoring

The repository contains the Suricata configuration, custom detection rules, Splunk input configuration, Python webhook script, network topology diagram and project documentation.
