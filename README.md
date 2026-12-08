# AWS IoT Live Pipeline — PLC Machine → AWS IoT Core → DynamoDB → Live Dashboard

A hands-on, end-to-end industrial IoT pipeline built on the AWS Free plan (region `ap-south-1`, Mumbai).
Real machine data from a PLC/HMI-based demo rig is published every 10 s over **MQTT/TLS (8883)** by a
**PUSR USR-M300** gateway (Node-RED) and flows through **AWS IoT Core** into **DynamoDB**, then to a
serverless **Lambda** dashboard. Monitoring, alerting and security hardening are included.

> Built by Elayarasan Ramalingam — Senior IIoT Solutions Architect (PLC/SCADA + AWS IoT).

## Architecture

```mermaid
flowchart LR
  M[PLC / HMI machine] --> G[PUSR M300 gateway<br/>Node-RED mqtt out]
  G -- "MQTT over TLS :8883<br/>X.509 cert + policy" --> IOT[AWS IoT Core]
  IOT --> R[IoT Rule<br/>SELECT ... FROM 'HyperGrid/+/+/data']
  R --> DDB[(DynamoDB<br/>ExpoMachineData)]
  R --> S3[(S3 data lake)] --> ATH[Athena]
  DDB --> L[Lambda<br/>dashboard + /data JSON]
  IOT --> L2[Rule: temp > 50] --> SNS[SNS] --> MAIL[Email]
  SNS --> SQS[SQS queue]
  SQS --> CW[CloudWatch alarm] --> OPS[SNS ops-alarms] --> MAIL2[Email]
  CT[CloudTrail] -.audit.-> IOT
```

## What it demonstrates
| Area | Implementation |
|---|---|
| Device identity | IoT Thing + X.509 certificate + least-privilege IoT policy (per-device) |
| Transport | MQTT over TLS 8883, topic hierarchy `HyperGrid/<deployment>/<gateway>/data` |
| Ingestion | IoT Rules Engine (SQL) → DynamoDB (partition `machine_id`, sort `ts`) |
| Serverless | Lambda reading DynamoDB with a read-only (`dynamodb:Query`) role |
| Data lake | IoT Rule → S3 → Athena (schema-on-read) |
| Monitoring | CloudWatch alarm + dashboard, SNS email, CloudTrail audit |
| Security | MFA, no access keys, Access Analyzer (0 findings), SSE encryption, KMS concepts |
| Cost | ~8,640 msgs/day ≈ a few cents/day; idle ≈ zero; Free plan, zero-spend budget |

## Repo layout
- `iot-rule/` — IoT Rule SQL
- `lambda/` — dashboard Lambda (Python)
- `iam/` — least-privilege policy examples
- `docs/` — lessons learned, security checklist

## Lessons learned (real debugging)
- IoT SQL does not accept backticks for keys with spaces (`HMI Alarm`) → store the whole `data` object and flatten in Lambda.
- `timestamp()` returns a Number → DynamoDB sort key type must be Number.
- Policy must be attached to the certificate or the device connects but cannot publish.
- Always verify the console Region before creating a resource (Lambda/test client landed in us-east-1 twice).
- Separate SNS topics for business alerts vs ops alarms to avoid alarm loops.
- Public Lambda Function URL (auth NONE) is demo-only → deleted afterwards; S3 Block Public Access ON.

## Security note
No keys, certificates or account identifiers are committed. See `.gitignore`.

## Author
Elayarasan Ramalingam · Hyderabad, India · github.com/EA000123
