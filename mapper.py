#!/usr/bin/env python3
import sys
import csv
import io

for line in sys.stdin:
    line = line.strip()
    if not line or line.startswith("Country,"):
        continue  # skip header

    try:
        fields = next(csv.reader(io.StringIO(line)))
    except Exception:
        continue

    if len(fields) != 30:
        continue  # ligne malformée

    (country, year, month, day_week, time_day, urban_rural, road_type,
     weather, visibility, nb_vehicles, speed_limit, age_group, gender,
     alcohol_level, fatigue, vehicle_cond, pedestrians, cyclists,
     severity, injuries, fatalities, response_time, traffic_volume,
     road_cond, cause, insurance, medical_cost, econ_loss, region, pop_density) = fields

    # Validation des champs critiques
    try:
        year_i = int(year)
        speed_i = float(speed_limit)
        alcohol_f = float(alcohol_level)
        severity_s = severity.strip()
    except ValueError:
        continue

    if year_i < 1990 or year_i > 2026:
        continue
    if speed_i < 0 or speed_i > 250:
        continue
    if alcohol_f < 0 or alcohol_f > 1:
        continue
    if severity_s not in ("Minor", "Moderate", "Severe", "Fatal"):
        continue

    # Normalisation simple
    weather_norm = weather.strip().title()
    road_cond_norm = road_cond.strip().title()

    out = "\t".join([
        country, year, month, day_week, time_day, urban_rural, road_type,
        weather_norm, visibility, nb_vehicles, speed_limit, age_group, gender,
        alcohol_level, fatigue, vehicle_cond, pedestrians, cyclists,
        severity_s, injuries, fatalities, response_time, traffic_volume,
        road_cond_norm, cause, insurance, medical_cost, econ_loss, region, pop_density
    ])
    print(out)
    