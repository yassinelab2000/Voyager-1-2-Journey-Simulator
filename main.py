import matplotlib.pyplot as plt
import math
import datetime as dt


# Constants :


AUToKM = 149_597_870.7 
SpeedOfLightKMS = 299_792.458 # km/s
EarthOrbitAU = 1 # the radius.
TAU = 2 * math.pi # 2π radians (full circle)
EarthAngleRefDate = dt.date(1977, 1, 1) #seting a reference point in time where Earth’s angle = 0 radians we picked that date just because Voyager launches were later that same year (August–September).

'''
Important**1000: 
In 2D model, we’ll treat the Sun as being at (0, 0) and Earth as moving in a perfect circle of radius 1.0 AU.
In math, a circle with radius = 1 centered at the origin (0, 0) is defined by this equation : x**2 + y**2 = 1.
Every point on that circle can be described using an angle 𝜃 .
The coordinates of that point are: (x, y) = (cos(angle) * 1, sin(angle) * 1) > Earth’s position at any given time depends on that angle.


'''
# I) User will need to choose a month and a date that we coverte to 01-MM-YYYY form :

print("Enter a date as MM-YYYY (e.g., 09-1977, 05-2011) or 'now' or 'today'.")
s = input("Date: ").strip().lower()

def getMonthYear(arg: str):
    if arg == "now" or arg == "today" :
        return dt.date.today().replace(day=1) # if user types "now" or "today" return today's month first day.
    # directly try to read it as MM-YYYY
    d = dt.datetime.strptime(arg, "%m-%Y").date()
    # always return first day of that month
    return d.replace(day=1)

date = getMonthYear(s)

# II) Calculates how many years have passed between two dates :

def yearsBetween(d1, d2):
    return (d2 - d1).days / 365.25
# eg : print(yearsBetween(dt.date(1977, 1, 1), dt.date(2025, 10, 8) )) > 48Years


# III) calculate The angle in radians : where Earth is in it's orbit for the user given date :

def earthAngleRadians(onDate):
    # how far around the Sun Earth has moved since EarthAngleRefDate
    y = yearsBetween(EarthAngleRefDate, onDate)
    return (y * TAU) % TAU #years to full orbit


'''
config :

> Speeds chosen so “today” roughly matches real distances ~160 AU and ~130 AU (very rough, constant speed).
> 1AU = 149,597,870.7 km
> year to Seconds = 365.25 Days × 24 Hours × 3600 Seconds = 31,557,600 Seconds
> average speed for voyager 1 and 2 is 15km/s - 17km/s so if Voyager 1 travels at 15 km/s for exemple :
  Speed (AU/year) = (15 * 31,557,600) / 149,597,870.7 = 3.17AU/year
> Voyager 1 is going roughly “northeast” (35°) | Voyager 2 is going roughly “southwest” (220°)
'''
# IV) General info :
Voyager1 = {
    "name": "Voyager 1",
    "launchDate": dt.date(1977, 9, 5),
    "speedAUPerYear": 3.35,     # constant average speed in AU/year (around 15.9 km/s)
    "directionDeg": 35,       # fixed direction in our simple 2D model
}

Voyager2 = {
    "name": "Voyager 2",
    "launchDate": dt.date(1977, 8, 20),
    "speedAUPerYear": 2.79,     # (around 13.2 km/s)
    "directionDeg": 220,
}

# V) Earth position coordinate (x, y in AU) in Orbit in user choosen date:

def earthPositionAU(onDate):
    ang = earthAngleRadians(onDate)
    x = EarthOrbitAU * math.cos(ang)
    y = EarthOrbitAU * math.sin(ang)
    return x, y


# VI) Years since launch - Distance from the sun to the probe (AU) - XY coordinate of the probe relative to the sun.. 
#     xE , yE coordinate of earth position relative to the sun - the straight-line distance from Earth to the probe in AU..
#     One-way light time Earth to Probe ( in min) :

def probeStateOnDate(probe, onDate):
    # Years since launch (pre-launch -> 0)
    tYears = yearsBetween(probe["launchDate"], onDate)
    if tYears < 0:
        tYears = 0 # we dont want negative values 

    # Distance from the sun to the probe (AU)
    rAU = 1 + probe["speedAUPerYear"] * tYears

    # Probe heliocentric coords
    theta = math.radians(probe["directionDeg"])
    x = rAU * math.cos(theta)
    y = rAU * math.sin(theta)

    # Earth heliocentric coords
    xE, yE = earthPositionAU(onDate)

    # The straight-line distance from Earth to the probe in (AU Euclidean norm)
    dEarthAU = math.hypot(x - xE, y - yE)

    # One-way light time (minutes)
    lightTimeMin = (dEarthAU * AUToKM) / SpeedOfLightKMS / 60.0

    return (x, y), rAU, dEarthAU, lightTimeMin

'''
Temperature in K at Distance:
> Using the solor equilibrium module:
  - Probe always exposed to the sun (state : barbecue mode).
  - Probe absorb sunlight and reflect radiation.
> The temperature will droms by square root of the distance.

'''
# VII) Temperature in K at certain distance :

def temperatureKAtDistance(rAU):
    # ~278 K at 1 AU, falling with 1/sqrt(r); floor at ~3 K
    if rAU <= 0:
        return 278.0
    t = 278.0 / math.sqrt(rAU)
    return t if t >= 3.0 else 3.0

# VIII) Organize and print values : 

def printProbeReport(probe, onDate):
    (x, y), rAU, dEarthAU, lightMin = probeStateOnDate(probe, onDate)
    T = temperatureKAtDistance(rAU)
    dKM = dEarthAU * AUToKM

    print(f"\n--- ({probe['name']}) — {onDate.strftime('%B %Y')} : ---")
    print(f"Coordinates (Sun-centered 2D):   x = {x:,.2f} AU,  y = {y:,.2f} AU")
    print(f"Distance from Earth:             {dEarthAU:,.2f} AU  (~{dKM:,.0f} km)")
    print(f"One-way radio signal time:       {lightMin:,.1f} minutes")
    print(f"Approx. temperature:             {T:,.1f} K")

printProbeReport(Voyager1, date)
printProbeReport(Voyager2, date)

#creat 2D Model on request 

def buildArrays(probe, startYear, endYear):
    distancesAU = []
    tempsK = []
    for y in range(startYear, endYear + 1):
        d = getMonthYear(f"01-{y}")
        (_, _), rAU, dEarthAU, _ = probeStateOnDate(probe, d)
        distancesAU.append(dEarthAU)
        tempsK.append(temperatureKAtDistance(rAU))
    return distancesAU, tempsK

#  2D model plot
wantPlot = input("\nDo you want a 2D model (Temperature vs Distance) form 1977 to today? (yes/no): ").strip().lower()

if wantPlot == "yes":
    startYear = 1977
    endYear = dt.date.today().year
    d1, T1 = buildArrays(Voyager1, startYear, endYear)
    d2, T2 = buildArrays(Voyager2, startYear, endYear)

    # Matplotlib plot: 
    plt.figure(figsize=(9, 6))
    plt.plot(d1, T1, marker='o', linestyle='-', label=Voyager1["name"])
    plt.plot(d2, T2, marker='o', linestyle='-', label=Voyager2["name"])
    plt.xlabel("Distance from Earth (AU)")
    plt.ylabel("Approx. Temperature (K)")
    plt.title(f"Voyager 1 & 2 | Temperature vs Distance ( {startYear}–{endYear} )")
    plt.grid(True, linestyle="--", linewidth=0.5, alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.show()


