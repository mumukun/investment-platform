"""Read-only Dashboard MCP verification. Print aggregate evidence only."""

import argparse
import http.client
import json
import os
from datetime import date
from urllib.parse import urlsplit


def transport(endpoint, token):
    url = urlsplit(endpoint)
    if (
        url.scheme != "https"
        or not url.hostname
        or url.username
        or url.password
        or url.query
        or url.fragment
        or not url.path.endswith("/api/ai/v1/mcp")
        or not token
    ):
        raise ValueError("需要完整 HTTPS MCP 地址和已授权的客户端凭证")

    def call(name, **arguments):
        if name not in {"list_datasets", "get_market_snapshot", "query_dataset"}:
            raise ValueError("只允许研究查询")
        conn = http.client.HTTPSConnection(url.hostname, url.port, timeout=30)
        body = json.dumps(
            dict(
                jsonrpc="2.0",
                id=1,
                method="tools/call",
                params=dict(name=name, arguments=arguments),
            )
        )
        try:
            conn.request(
                "POST",
                url.path,
                body,
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json, text/event-stream",
                    "Authorization": "Bearer " + token,
                },
            )
            response = conn.getresponse()
            if response.status != 200:
                raise ValueError("MCP HTTP %s" % response.status)
            result = json.load(response).get("result", {})
            if result.get("isError") or "structuredContent" not in result:
                raise ValueError("MCP 查询失败 " + name)
            return result["structuredContent"]
        finally:
            conn.close()

    return call


def check(call, day, keys):
    catalog = call("list_datasets", metadata_only=True)
    allowed = {row["dataset"] for row in catalog["datasets"]}
    if not keys or set(keys) - allowed:
        raise ValueError("请明确指定已授权数据集，未执行数据读取")
    for key in keys:
        summary = call(
            "get_market_snapshot", datasets=[key], as_of=day, summary_only=True
        )["datasets"]
        detail = call("query_dataset", dataset=key, as_of=day, limit=1)
        fields = (
            "dataset",
            "requested_date",
            "actual_date",
            "quality",
            "rules_version",
            "count",
        )
        if (
            len(summary) != 1
            or detail.get("dataset") != key
            or detail.get("requested_date") != day
            or detail.get("availability") != "published"
            or detail.get("quality") in (None, "unavailable", "stale")
            or not detail.get("actual_date")
            or date.fromisoformat(detail["actual_date"]) > date.fromisoformat(day)
            or (
                key in ("short", "swing", "stage_high", "low_stability", "rebound")
                and detail["actual_date"] != day
            )
            or type(detail.get("count")) is not int
            or detail["count"] < 0
            or bool(detail["count"]) != bool(detail["items"])
            or any(detail.get(k) != summary[0].get(k) for k in fields)
        ):
            raise ValueError(key + " 未发布、过期或摘要与明细不一致，请核对实际数据")
        yield {k: detail.get(k) for k in fields}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("endpoint")
    parser.add_argument("day", type=date.fromisoformat)
    parser.add_argument("datasets", nargs="+")
    args = parser.parse_args()
    rpc = transport(args.endpoint, os.environ.get("DASHBOARD_AI_TOKEN"))
    for row in check(rpc, args.day.isoformat(), args.datasets):
        print(json.dumps(row, ensure_ascii=False))
