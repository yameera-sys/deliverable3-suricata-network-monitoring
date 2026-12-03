# Deliverable 3 – Suricata Network Monitoring

## 1. Project Overview

This project implements a network intrusion detection system using Suricata, Splunk and a Python webhook receiver.

The objective is to monitor network traffic between an attacker and victim, detect suspicious ICMP activity, forward security events to Splunk, and trigger an alert notification through a webhook.

## 2. Network Architecture

The lab consists of:

- Attacker network namespace: 10.10.0.2
- Victim network namespace: 10.10.0.3
- Linux bridge: br0
- Dedicated monitoring interface: span-sensor
- Traffic mirroring using Linux tc mirred
- Suricata IDS monitoring mirrored traffic

Traffic entering and leaving the victim interface is mirrored to the monitoring interface for inspection by Suricata.

Refer to the topology diagram in the `diagrams` directory.

## 3. Suricata Configuration

Suricata monitors the mirrored traffic through `span-sensor`.

The custom ICMP sweep detection rule is:

```text
alert icmp any any -> $HOME_NET any (msg:"LAB ICMP sweep"; itype:8; threshold:type threshold, track by_src, count 10, seconds 5; priority:2; sid:1000010; rev:1;)
