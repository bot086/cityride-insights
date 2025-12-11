# scripts/generate_rides.py
import csv
import random
from datetime import datetime, timedelta
import os

# Adjust this to control the number of records. Needs to be >= 60000.
NUM = 100000  # produce 100k records by default

OUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw')
os.makedirs(OUT_DIR, exist_ok=True)
OUT = os.path.join(OUT_DIR, 'rides.csv')

zones = [
    'Downtown','Airport','Uptown','Suburb','Midtown','University',
    'Harbor','OldTown','Industrial','Parkside','Riverside','EastSide',
    'WestEnd','NorthPoint','SouthGate'
]
payment_methods = ['card','cash','wallet','upi','apple_pay','google_pay']
start_dt = datetime(2023, 1, 1)

with open(OUT, 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow([
        'ride_id','pickup_ts','dropoff_ts','pickup_zone','dropoff_zone',
        'distance_km','fare','surge','ride_type','payment_method'
    ])
    for i in range(NUM):
        ride_id = f"R{i+1:07d}"
        # random datetime within 2 years range
        start = start_dt + timedelta(minutes=random.randint(0, 60*24*365*2))
        duration_min = random.randint(3, 90)
        end = start + timedelta(minutes=duration_min)
        pickup = random.choice(zones)
        drop = random.choice(zones)
        # avoid same zone sometimes (makes sense for trips)
        if random.random() < 0.1:
            drop = pickup
        dist = round(random.random() * 40 + 0.2, 2)  # 0.2 - 40.2 km
        base_fare = 30 + 10 * dist + random.uniform(-8, 12)
        surge = 1 if random.random() < 0.12 else 0
        fare = round(base_fare * (1.5 if surge else 1) + random.uniform(-3, 6), 2)
        ride_type = random.choice(['solo', 'pool', 'lux'])
        payment = random.choice(payment_methods)
        writer.writerow([
            ride_id, start.isoformat(), end.isoformat(), pickup, drop,
            dist, fare, surge, ride_type, payment
        ])

print(f"Generated {NUM} records to {OUT}")
