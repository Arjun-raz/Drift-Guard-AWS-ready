import argparse
import json
from datetime import datetime, timezone
import boto3


def load_state(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def scan_aws(region):
    ec2 = boto3.client("ec2", region_name=region)
    instances = {}
    reservations = ec2.describe_instances().get("Reservations", [])
    for r in reservations:
        for inst in r.get("Instances", []):
            state = inst.get("State", {}).get("Name")
            if state != "terminated":
                instances[inst["InstanceId"]] = {
                    "instance_type": inst.get("InstanceType"),
                    "state": state,
                }

    security_groups = {}
    for sg in ec2.describe_security_groups().get("SecurityGroups", []):
        open_rules = []
        for perm in sg.get("IpPermissions", []):
            from_port = perm.get("FromPort")
            to_port = perm.get("ToPort")
            for rng in perm.get("IpRanges", []):
                if rng.get("CidrIp") == "0.0.0.0/0":
                    open_rules.append((from_port, to_port))
        security_groups[sg["GroupId"]] = {
            "group_name": sg.get("GroupName"),
            "open_rules": open_rules,
        }

    return {"instances": instances, "security_groups": security_groups}


def detect_drift(desired, live):
    findings = []
    desired_instances = desired.get("instances", {})
    live_instances = live.get("instances", {})

    for inst_id, spec in desired_instances.items():
        if inst_id not in live_instances:
            findings.append({
                "severity": "HIGH",
                "kind": "MISSING_IN_AWS",
                "resource_id": inst_id,
                "resource_type": "aws_instance",
                "detail": "Resource exists in Terraform state but was deleted or not found in AWS.",
            })
        else:
            tf_type = spec.get("instance_type")
            aws_type = live_instances[inst_id].get("instance_type")
            if tf_type and aws_type and tf_type != aws_type:
                findings.append({
                    "severity": "MEDIUM",
                    "kind": "ATTRIBUTE_DRIFT",
                    "resource_id": inst_id,
                    "resource_type": "aws_instance",
                    "detail": f"instance_type drifted: tf={tf_type}, aws={aws_type}",
                })

    for sg_id, sg in live.get("security_groups", {}).items():
        for from_port, to_port in sg.get("open_rules", []):
            severity = "CRITICAL" if from_port in (22, 3389) else "HIGH"
            findings.append({
                "severity": severity,
                "kind": "OPEN_INGRESS_RULE",
                "resource_id": sg_id,
                "resource_type": "aws_security_group",
                "detail": f"Public 0.0.0.0/0 ingress on ports {from_port}-{to_port} ({sg.get('group_name')})",
            })

    return findings


def build_report(region, desired, live, findings):
    counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for f in findings:
        sev = f.get("severity", "LOW")
        counts[sev] = counts.get(sev, 0) + 1

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "region": region,
        "summary": {
            "desired_count": len(desired.get("instances", {})),
            "live_count": len(live.get("instances", {})),
            "findings_count": len(findings),
            "critical": counts["CRITICAL"],
            "high": counts["HIGH"],
            "medium": counts["MEDIUM"],
            "low": counts["LOW"],
        },
        "findings": findings,
    }


def main():
    parser = argparse.ArgumentParser(description="DriftGuard AWS scanner")
    parser.add_argument("--state", required=True, help="Path to desired state JSON")
    parser.add_argument("--region", default="ap-south-1", help="AWS region")
    parser.add_argument("--out", default="drift-report.json", help="Output report path")
    args = parser.parse_args()

    desired = load_state(args.state)
    live = scan_aws(args.region)
    findings = detect_drift(desired, live)
    report = build_report(args.region, desired, live, findings)

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"Wrote {args.out} with {len(findings)} findings.")


if __name__ == "__main__":
    main()
