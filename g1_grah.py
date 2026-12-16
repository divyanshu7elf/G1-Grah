import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider

#Grid Resolution : 2 degrees per cell
LAT_POINTS = 90

LON_POINTS = 180

# 1D coordinate axes : South-to-North (-90 to +90) , West-to-East (-180 to 180)
lats = np.linspace(-90,90,LAT_POINTS)
lons = np.linspace(-180,180,LON_POINTS)

# 2D coordinate grids so every cell knows its exact location
LON, LAT = np.meshgrid(lons,lats)

#start with a completely flat planet ( elevation = 0 meters everywhere)
elevation = np.zeros((LAT_POINTS,LON_POINTS))
print(f"G1 Grah initialized {elevation.shape[0]} x {elevation.shape[1]} cells")

#convert degrees to radians so that our waves wrap seamlessly around the golbe
lat_r , lon_r = np.radians(LAT) , np.radians(LON)

#Layer large continetal waves + smaller mountain waves ( in meters )
elevation += 3000 * np.sin(2 * lon_r) * np.cos(lat_r)
elevation += 2000 * np.cos(3 * lon_r + 1.0) * np.sin(2 * lat_r)
elevation += 1200 * np.sin(5 * lon_r - 0.5) * np.cos(3 * lat_r)
elevation -= 1000 # Lower the baseline so that most of planet sits underwater 

''' #Draw G1 Grah's elevation map
plt.figure(figsize=(10,5))
plt.pcolormesh(LON,LAT, elevation, cmap="terrain", shading="auto")
plt.colorbar(label="Elevation (m)")
plt.title("G1 Grah - Topology (Phase 1)")
plt.show()
'''

#Define sea level and create True/False masks for land and ocean
SEA_LEVEL = 0.0
is_land = elevation > SEA_LEVEL
is_ocean = ~is_land

#Area weight for each cell ( cells shrink towards the poles as cos(latitude))
cell_weights = np.cos(lat_r)
ocean_pct = 100 * np.sum(is_ocean * cell_weights) / np.sum(cell_weights)
print(f"Ocean coverage : {ocean_pct:.1f}% | Land Coverage: {100 - ocean_pct:.1f}%")


'''#plot ocean and land separately , plus a black coastline right at 0m
plt.figure(figsize=(10,5))
plt.pcolormesh(LON, LAT, np.where(is_ocean,elevation,np.nan), cmap="Blues_r", shading="auto") 
plt.pcolormesh(LON, LAT, np.where(is_land, elevation, np.nan), cmap="terrain", vmin = -1500, vmax = 4500, shading="auto" )
plt.contour(LON,LAT, elevation, levels= [SEA_LEVEL], colors = "black", linewidths = 0.8)
plt.title(f"G1 Grah - Continenets and Ocean ({ocean_pct:.1f}% Ocean)")
plt.show()
'''

#Starlight and Albedo
SOLAR_CONSTANT = 1361.0 #Incoming solar radiation ( W/m^2)
insolation = (SOLAR_CONSTANT/np.pi) * np.cos(lat_r)

#Albedo : Fraction of sunlight back to space ( 0 = absorb all , 1 = mirror)
albedo = np.where (is_ocean, 0.08, 0.28)
absorbed_solar = insolation * (1 - albedo)

#Area-weighted global average of absorbed sunlight 
avg_absorbed = np.sum(absorbed_solar * cell_weights) / np.sum(cell_weights)
print(f"Global avg absorbed sunlight: {avg_absorbed:.1f} W/m^2")

'''#Plot for Insolation
plt.figure(figsize=(10,5))
plt.pcolormesh(LON,LAT, absorbed_solar , cmap="inferno" , shading="auto")
plt.colorbar(label='Absorbed Solar Energy (W/m^2)')
plt.contour(LON,LAT, elevation, levels=[SEA_LEVEL], colors="cyan", linewidths= 0.7)
plt.title("G1 Grah - Absorbed Sunlight")
plt.show()
'''

#Surface Temperatue & Greenhouse Effect
SIGMA = 5.67e-8 # Stefan Boltzmann Constant 
EMISSIVITY = 0.72 #Fraction of heat escaping to space 

temp_K = (absorbed_solar / (EMISSIVITY * SIGMA)) ** 0.25
temp_C = temp_K - 273.15

avg_temp_C = np.sum(temp_C * cell_weights) / np.sum(cell_weights)
print(f"Avg Temp: {avg_temp_C:.1f} °C | Min: {temp_C.min():.1f} °C | Max: {temp_C.max():.1f} °C ")


'''
plt.figure(figsize=(10,5))
mesh = plt.pcolormesh(LON, LAT, temp_C, cmap="coolwarm" , vmin=-50, vmax=50, shading="auto")
plt.contour(LON, LAT, elevation, levels=[SEA_LEVEL], colors="black", linewidths=0.7)
plt.colorbar(mesh, label="Surface Temperature (°C)")
plt.title(f"G1 Grah - SUrface Temperature (Avg: {avg_temp_C:.1f} °C)")
plt.show()
'''
# Instantaneous Day & Night
subsolar_lon = 0.0 # Longitude where it is currently high noon (degrees)
hour_angle = np.radians(LON - subsolar_lon)

# Sun's height in the sky: Positive = day, negative = night ( Clamped to 0)
cos_zenith = np.cos(lat_r) * np.cos(hour_angle) #angle of sun
instant_insolation = SOLAR_CONSTANT * np.maximum(0.0,cos_zenith)
instant_absorbed = instant_insolation * (1 - albedo)

'''
plt.figure(figsize=(10,5))
mesh = plt.pcolormesh(LON,LAT, instant_absorbed, cmap="inferno", shading="auto")
plt.contour(LON,LAT, elevation, levels=[SEA_LEVEL], colors="cyan", linewidths=0.7)
plt.colorbar(mesh, label="Instantaneoys Absorbed Sunlight ( W/m^2)")
plt.title(f"Day & Night ( Noon at {subsolar_lon} °)")
plt.show()
'''


#ADD a slider for subsolar_lon
fig, ax = plt.subplots(figsize=(10,5.5))
plt.subplots_adjust(bottom=0.2)
mesh = plt.pcolormesh(LON,LAT, instant_absorbed, cmap="inferno",vmin=0, vmax=SOLAR_CONSTANT, shading="auto")
ax.contour(LON,LAT, elevation, levels=[SEA_LEVEL], colors="cyan", linewidths=0.7)
fig.colorbar(mesh, ax=ax, label="Instantaneous Absorbed SUnlight ( W/m²)")
ax.set_title("Interactive Day & Night")

'''
lon_slider = Slider(plt.axes([0.2,0.06,0.55,0.04]), "Noon Lon (°)", -180,180, valinit = 0.0)

def update(val):
    cos_z = np.cos(lat_r) * np.cos(np.radians(LON - val))
    mesh.set_array(SOLAR_CONSTANT *  np.maximum(0.0, cos_z) *  (1 - albedo))
    fig.canvas.draw_idle()


lon_slider.on_changed(update)
plt.show()
'''

lon_slider = Slider(plt.axes([0.2,0.08,0.55,0.03]), "Noon Lone (°)", -180, 180, valinit=0.0)
lat_slider = Slider(plt.axes([0.2,0.03,0.55,0.03]), "Sun Lat (°)",-23.5,23.5 , valinit=23.5) 

def update(_):
    dec = np.radians(lat_slider.val)
    ha = np.radians(LON - lon_slider.val)
    cos_z = np.sin(lat_r) * np.sin(dec) + np.cos(lat_r) * np.cos(dec) * np.cos(ha)
    mesh.set_array(SOLAR_CONSTANT * np.maximum(0.0, cos_z) * ( 1 - albedo))
    fig.canvas.draw_idle()

lon_slider.on_changed(update)
lat_slider.on_changed(update)

update(None)
plt.show()