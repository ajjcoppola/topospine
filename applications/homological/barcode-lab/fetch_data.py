"""Optional refresh of the two public cutouts. The offline build uses the CSV snapshots."""
import csv
import io
import json
import subprocess
from pathlib import Path
from urllib.parse import urlencode

HERE = Path(__file__).resolve().parent
TRANSIT = ("https://services.arcgis.com/xOi1kZaI0eWDREZv/arcgis/rest/services/"
           "NTAD_National_Transit_Map_Stops/FeatureServer/0/query")
SKY = "https://skyserver.sdss.org/dr18/SkyServerWS/SearchTools/SqlSearch"
QUERY = """SELECT specobjid,ra,dec,z FROM SpecObj
WHERE class='GALAXY' AND zWarning=0 AND z BETWEEN 0.05 AND 0.065
AND ra BETWEEN 175 AND 190 AND dec BETWEEN 0 AND 15 ORDER BY specobjid"""


def get(url, **params):
    return subprocess.check_output([
        "curl", "-fsSL", "--connect-timeout", "8", "--retry", "2",
        "--max-time", "40", url + "?" + urlencode(params)
    ]).decode("utf-8-sig")


def transit():
    data = json.loads(get(
        TRANSIT, f="json", returnGeometry="false",
        where="ntd_id='90015' AND stop_lon BETWEEN -122.47 AND -122.42 "
              "AND stop_lat BETWEEN 37.754 AND 37.785",
        outFields="stop_id,stop_name,stop_lat,stop_lon,download_date",
    ))
    if data.get("exceededTransferLimit") or not data.get("features"):
        raise ValueError(f"Incomplete BTS response: {data.get('error')}")
    return sorted((f["attributes"] for f in data["features"]), key=lambda r: r["stop_id"])


def sky():
    text = get(SKY, cmd=" ".join(QUERY.splitlines()), format="csv")
    rows = list(csv.DictReader(io.StringIO(text.removeprefix("#Table1").lstrip())))
    if not rows or set(rows[0]) != {"specobjid", "ra", "dec", "z"}:
        raise ValueError("Expected a DR18 SpecObj table")
    return rows


if __name__ == "__main__":
    for name, fetch in [("stops", transit), ("galaxies", sky)]:
        rows = fetch()
        with (HERE / f"{name}.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        print(name, len(rows))
