"""Refresh the embedded CSV snapshot, M, and DAX in Outreach.SemanticModel."""
import base64
import json
import zlib
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

ROOT = Path(__file__).resolve().parent
BI = ROOT / "powerbi"
MODEL = BI / "Outreach.SemanticModel" / "model.bim"
NUMBERS = ("sent", "delivered", "opened", "clicked", "leads")
BASE = {"load_id": "int64", "report_date": "dateTime", "channel": "string", "campaign_code": "string"}
SCHEMA = {
    "Campaign": {"campaign_code": "string", "campaign_name": "string", "budget_azn": "decimal"},
    "ChannelDaily": {**BASE, **dict.fromkeys(NUMBERS, "int64"), "spend_azn": "decimal"},
    "RejectedLoads": {**BASE, "reject_reason": "string"},
    "Calendar": {"Date": "dateTime", "Month": "string"},
}


def snapshot():
    raw = (ROOT / "data/channel_export.csv").read_bytes()
    compressed = zlib.compress(raw, 9)[2:-4]  # Power Query expects raw DEFLATE.
    text = base64.b64encode(compressed).decode("ascii")
    parts = " & ".join(f'"{text[i:i+12000]}"' for i in range(0, len(text), 12000))
    return f"Binary.Decompress(Binary.FromText({parts}, BinaryEncoding.Base64), Compression.Deflate)"


def measures():
    result = []
    for line in (BI / "measures.dax").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        name, expr = line.split(" = ", 1)
        fmt = "#,0"
        if name.endswith((" Rate", " Share", " MoM")) or name == "Budget Used":
            fmt = "0.00%"
        elif name in ("Cost per Lead", "Spend", "Budget", "Remaining Budget", "Spend Running"):
            fmt = '#,0.00 "AZN"'
        result.append({"name": name, "expression": expr, "formatString": fmt})
    return result


def model():
    blocks = (BI / "queries.pq").read_text(encoding="utf-8").strip().split("\n\n")
    queries = dict(block.removeprefix("// ").split("\n", 1) for block in blocks)
    checked = queries.pop("CheckedLoads")
    file = 'File.Contents(DataFolder & "channel_export.csv")'
    if file not in checked:
        raise ValueError("Review the source expression before embedding the export")
    checked = checked.replace(file, snapshot())
    queries["Calendar"] = """let
    Days = List.Dates(#date(2026,1,1), 365, #duration(1,0,0,0)),
    Dates = Table.FromColumns({Days}, type table [Date=date]),
    WithMonth = Table.AddColumn(Dates, "Month", each Date.ToText([Date], "yyyy-MM", "en-US"), type text)
in
    WithMonth"""
    tables = []
    for name, fields in SCHEMA.items():
        columns = []
        for field, dtype in fields.items():
            col = {"name": field, "sourceColumn": field, "dataType": dtype, "summarizeBy": "none"}
            if dtype == "dateTime":
                col["formatString"] = "yyyy-MM-dd"
            if (name, field) == ("Calendar", "Date"):
                col["isKey"] = True
            columns.append(col)
        t = {"name": name, "columns": columns, "partitions": [
            {"name": name, "mode": "import", "source": {"type": "m", "expression": queries[name].splitlines()}}
        ]}
        if name == "Calendar":
            t["dataCategory"] = "Time"
        if name == "ChannelDaily":
            t["measures"] = measures()
        tables.append(t)
    links = [{"name": str(uuid5(NAMESPACE_URL, "outreach/" + target)), "fromTable": "ChannelDaily",
              "fromColumn": key, "toTable": target, "toColumn": lookup}
             for key, target, lookup in [("report_date", "Calendar", "Date"),
                                         ("campaign_code", "Campaign", "campaign_code")]]
    return {"name": "Outreach", "compatibilityLevel": 1600,
            "model": {"culture": "en-US", "sourceQueryCulture": "en-US",
                      "defaultPowerBIDataSourceVersion": "powerBI_V3",
                      "expressions": [{"name": "CheckedLoads", "kind": "m", "expression": checked.splitlines()}],
                      "tables": tables, "relationships": links,
                      "annotations": [{"name": "__PBI_TimeIntelligenceEnabled", "value": "0"}]}}


if __name__ == "__main__":
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    MODEL.write_text(json.dumps(model(), indent=2) + "\n", encoding="utf-8")
