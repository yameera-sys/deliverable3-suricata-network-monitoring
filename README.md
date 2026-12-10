# Deliverable 3 – Suricata Network Monitoring

## 1. Project Overview

This project implements a network intrusion detection and monitoring lab using Suricata, Splunk and a Python webhook receiver.

The lab monitors mirrored network traffic, detects ICMP activity, forwards Suricata events to Splunk and demonstrates webhook alert delivery.

## 2. Network Architecture

The lab uses:

- Attacker namespace: `attacker` – `10.10.0.2`
- Victim namespace: `victim` – `10.10.0.3`, `10.10.0.4`, `10.10.0.5`, `10.10.0.6`
- Linux bridge: `br0`
- Host-side interfaces: `p-attacker` and `p-victim`
- Monitoring veth pair: `span-out` and `span-sensor`
- Traffic mirroring: Linux `tc` with `mirred`
- IDS: Suricata monitoring `span-sensor`

Traffic entering and leaving the victim interface is mirrored to the monitoring interface for inspection.

The current verified setup uses ingress and root qdiscs with `u32` mirroring filters on `p-victim`. This supersedes earlier lab commands used during troubleshooting.

## 3. Suricata Configuration

Suricata monitors `span-sensor` using AF_PACKET.

Verified settings:

- Interface: `span-sensor`
- Threads: `1`
- Cluster ID: `100`
- Cluster type: `cluster_flow`

Configuration validation was performed using:

`sudo suricata -T -c suricata/suricata.yaml`

The final rule-loading evidence is maintained in the `screenshots` directory.

### Custom Rules

- SID `1000001`: DNS detection for `suricata.io`.
- SID `1000002`: HTTP User-Agent detection for `DELIVERABLE3-TEST`.
- SID `1000010`: ICMP echo-request candidate alert classified as attempted reconnaissance.
- SID `1000011`: ICMP smoke-test rule used to verify live event ingestion.

SID `1000011` is a pipeline health test, not a threat finding.

## 4. Splunk Monitoring and Correlation

Suricata events are forwarded from `eve.json` into the `suricata` Splunk index.

The ICMP multi-host detection is performed in Splunk rather than by treating an individual Suricata alert as a completed sweep.

The correlation identifies a source generating ICMP alerts to at least three distinct destination IP addresses within a five-second window.

A low-rate single-destination ping test was used as a negative test. A multi-host test was used to verify the correlation.

SID `1000011` is displayed separately in the Live Ingestion Health dashboard panel, with its last-seen timestamp, and is excluded from threat findings.

## 5. Webhook Integration

A Python HTTP webhook receiver accepts Splunk alert payloads and writes received events to a JSON Lines log in the user's home directory.

The receiver was tested using a Splunk webhook action. Successful delivery was verified using the receiver output, JSONL log and Splunk internal logs showing HTTP 200.

The webhook receiver script is located at:

`webhook/splunk_webhook.py`

## 6. Licensing

The Splunk Enterprise trial has a recorded expiry date. The project documents the alerting limitation after trial expiry and does not depend on purchasing a paid licence.

## 7. Evidence and Project Files

- `screenshots/` – configuration, testing, dashboard, webhook and licensing evidence.
- `suricata/` – Suricata configuration and local detection rules.
- `splunk/` – Splunk input and alert configuration documentation.
- `webhook/` – Python webhook receiver.
- `diagrams/` – network topology diagram.
- `Deliverable3_Final_Report.md` – final project report.

## 8. Reproducibility Notes

The documented network setup reflects the final verified lab configuration and supersedes earlier commands used during troubleshooting.

The topology, interface names, mirroring configuration, Suricata settings and Splunk correlation logic should be checked against the accompanying configuration files and evidence before reproducing the lab.

## 9. Network Lab Reproduction Commands

The following documents the current verified network topology. Run only in a disposable lab environment; do not rerun on an already configured environment.

### Create namespaces, bridge and veth interfaces

```bash
sudo ip netns add attacker
sudo ip netns add victim
sudo ip link add br0 type bridge
sudo ip link set br0 up

sudo ip link add p-attacker type veth peer name v-attacker
sudo ip link add p-victim type veth peer name v-victim

sudo ip link set v-attacker netns attacker
sudo ip link set v-victim netns victim

sudo ip link set p-attacker master br0
sudo ip link set p-victim master br0
sudo ip link set p-attacker up
sudo ip link set p-victim up

sudo ip netns exec attacker ip link set lo up
sudo ip netns exec attacker ip link set v-attacker up
sudo ip netns exec victim ip link set lo up
sudo ip netns exec victim ip link set v-victim up

sudo ip netns exec attacker ip addr add 10.10.0.2/24 dev v-attacker
sudo ip netns exec victim ip addr add 10.10.0.3/24 dev v-victim
sudo ip netns exec victim ip addr add 10.10.0.4/24 dev v-victim
sudo ip netns exec victim ip addr add 10.10.0.5/24 dev v-victim
sudo ip netns exec victim ip addr add 10.10.0.6/24 dev v-victim
```

### Create the monitoring link

```bash
sudo ip link add span-out type veth peer name span-sensor
sudo ip link set span-out up
sudo ip link set span-sensor up
sudo ip link set span-sensor promisc on
```

### Configure traffic mirroring on p-victim

```bash
sudo tc qdisc add dev p-victim handle ffff: ingress
sudo tc filter add dev p-victim parent ffff: protocol all u32 match u32 0 0 action mirred egress mirror dev span-out

sudo tc qdisc add dev p-victim root handle 1: prio
sudo tc filter add dev p-victim parent 1: protocol all u32 match u32 0 0 action mirred egress mirror dev span-out
```

### Configure forwarding rules

```bash
sudo iptables -I FORWARD 1 -m physdev --physdev-in p-victim --physdev-out p-attacker -j ACCEPT
sudo iptables -I FORWARD 1 -m physdev --physdev-in p-attacker --physdev-out p-victim -j ACCEPT
```
