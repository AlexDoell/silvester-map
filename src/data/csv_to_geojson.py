import argparse
import csv
import json
import re
import sys

REQUIRED_COLUMNS = {
    "Kategorie", "Ort", "Straße", "Breitengrad", "Längengrad",
    "Polygon", "Radius 1", "Radius 2",
}

COORDINATE_PATTERN = re.compile(
    r"\[\s*([-+]?(?:\d+(?:\.\d*)?|\.\d+))\s*,\s*"
    r"([-+]?(?:\d+(?:\.\d*)?|\.\d+))\s*\]"
)


def find_delimiter(sample):
    """Erkennt Komma, Semikolon oder Tabulator anhand der CSV-Kopfzeile."""
    header_line = sample.splitlines()[0]

    for delimiter in (";", ",", "\t"):
        header = next(csv.reader([header_line], delimiter=delimiter))
        if REQUIRED_COLUMNS.issubset(set(header)):
            return delimiter

    raise ValueError(
        "CSV-Kopfzeile nicht erkannt. Erwartet werden die Spalten: "
        + ", ".join(sorted(REQUIRED_COLUMNS))
    )


def parse_number(value):
    """Liest Zahlen mit Punkt oder deutschem Dezimalkomma; leere Werte werden None."""
    if value is None:
        return None

    value = value.strip()
    if not value:
        return None

    if "," in value and "." not in value:
        value = value.replace(",", ".")

    try:
        return float(value)
    except ValueError:
        return None


def parse_radius(value):
    number = parse_number(value)
    if number is not None and number.is_integer():
        return int(number)
    return number


def parse_polygon(value):
    """Liest Koordinatenpaare aus dem Polygon-Text und schließt den Ring bei Bedarf."""
    if not value or not value.strip():
        return None

    coordinates = [
        [float(lon), float(lat)]
        for lon, lat in COORDINATE_PATTERN.findall(value)
    ]

    if len(coordinates) < 3:
        return None

    if coordinates[0] != coordinates[-1]:
        coordinates.append(coordinates[0])

    # Ein GeoJSON-LinearRing benötigt mindestens vier Positionen.
    if len(coordinates) < 4:
        return None

    return coordinates


def main():
    parser = argparse.ArgumentParser(
        description="Konvertiert eine POI-CSV in eine GeoJSON-FeatureCollection."
    )
    parser.add_argument("csv_datei", help="Pfad zur Eingabe-CSV")
    parser.add_argument(
        "geojson_datei",
        nargs="?",
        default="pois.geojson",
        help="Pfad für die Ausgabe (Standard: pois.geojson)",
    )
    args = parser.parse_args()

    features = []
    warnings = []
    poi_number = 0

    with open(args.csv_datei, "r", encoding="utf-8-sig", newline="") as csv_file:
        sample = csv_file.read(8192)
        csv_file.seek(0)

        delimiter = find_delimiter(sample)
        reader = csv.DictReader(csv_file, delimiter=delimiter)

        for row in reader:
            if not row or not any(value and value.strip() for value in row.values()):
                continue

            poi_number += 1
            poi_id = f"poi-{poi_number}"
            name = f"{(row.get('Straße') or '').strip()}, {(row.get('Ort') or '').strip()}"
            poi_type = (row.get("Kategorie") or "").strip()

            longitude = parse_number(row.get("Längengrad"))
            latitude = parse_number(row.get("Breitengrad"))
            radius1 = parse_radius(row.get("Radius 1"))
            radius2 = parse_radius(row.get("Radius 2"))
            polygon = parse_polygon(row.get("Polygon"))

            properties = {
                "id": poi_id,
                "name": name,
                "type": poi_type,
            }

            if polygon:
                # Bei POIs mit Fläche liegen die Radien am Polygon-Feature,
                # wie im Beispielschema.
                if longitude is not None and latitude is not None:
                    features.append({
                        "type": "Feature",
                        "id": f"{poi_id}-marker",
                        "geometry": {
                            "type": "Point",
                            "coordinates": [longitude, latitude],
                        },
                        "properties": {
                            **properties,
                            "radius1": None,
                            "radius2": None,
                        },
                    })

                features.append({
                    "type": "Feature",
                    "id": f"{poi_id}-polygon",
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [polygon],
                    },
                    "properties": {
                        **properties,
                        "radius1": radius1,
                        "radius2": radius2,
                    },
                })
            elif longitude is not None and latitude is not None:
                features.append({
                    "type": "Feature",
                    "id": poi_id,
                    "geometry": {
                        "type": "Point",
                        "coordinates": [longitude, latitude],
                    },
                    "properties": {
                        **properties,
                        "radius1": radius1,
                        "radius2": radius2,
                    },
                })
            else:
                warnings.append(
                    f"Zeile {poi_number + 1}: weder gültige Koordinaten "
                    "noch ein verwendbares Polygon – übersprungen."
                )

    geojson = {
        "type": "FeatureCollection",
        "comment": "Possible types: Check existing Markers in src/assets/markers",
        "features": features,
    }

    with open(args.geojson_datei, "w", encoding="utf-8") as output_file:
        json.dump(geojson, output_file, ensure_ascii=False, indent=2)
        output_file.write("\n")

    print(f"{len(features)} GeoJSON-Features geschrieben: {args.geojson_datei}")
    for warning in warnings:
        print("Warnung:", warning, file=sys.stderr)


if __name__ == "__main__":
    main()