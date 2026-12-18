from datetime import timedelta

from inventory import read


def analyze(cw, instance, now, errors):
    if instance["state"] != "running":
        return {"decision": "not_running"}
    end = now.replace(minute=0, second=0, microsecond=0)
    start = end - timedelta(days=7)
    metrics = {"CPUUtilization": ["Average", "Maximum"],
               "NetworkIn": ["Sum"], "NetworkOut": ["Sum"]}
    if instance["type"].startswith("t"):
        metrics["CPUCreditBalance"] = ["Minimum"]
    report = dict(start=start.isoformat(), end=end.isoformat(), period_seconds=3600)
    common = None
    for name, stats in metrics.items():
        def fetch():
            return cw.get_metric_statistics(
                Namespace="AWS/EC2", MetricName=name, Statistics=stats,
                Dimensions=[dict(Name="InstanceId", Value=instance["id"])],
                StartTime=start, EndTime=end, Period=3600)["Datapoints"]

        points = read(errors, instance["id"] + "/" + name, fetch) or []
        hours = {p["Timestamp"] for p in points}
        common = hours if common is None else common & hours
        report[name] = {"hours": len(hours)}
        for stat in stats:
            values = [p[stat] for p in points]
            if values:
                aggregate = {"Minimum": min, "Maximum": max, "Sum": sum,
                             "Average": lambda x: sum(x) / len(x)}[stat]
                report[name][stat] = aggregate(values)
    report["common_hours"] = len(common)
    cpu = report["CPUUtilization"]
    if len(common) < 135:
        decision = "insufficient_data"
    elif (instance["type"] == "t3.micro" and cpu["Average"] < 5
          and cpu["Maximum"] < 40 and report["CPUCreditBalance"]["Minimum"] > 0):
        decision = "test_t3.nano_after_ram_network_latency_review"
    else:
        decision = "keep_and_monitor"
    return dict(report, decision=decision)
