from turtle import color
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.basemap import Basemap



fig = plt.figure(figsize=(5, 5))

m = Basemap(projection='lcc', lat_0=60, lon_0=-87,area_thresh=10000,
            width=7000000, height=4600000, resolution='i')




m.fillcontinents(color="#D7EDD2", lake_color='#DDEEFF')
m.drawlsmask(ocean_color='#DDEEFF')
m.drawmapboundary(fill_color="#DDEEFF")
m.drawcountries()
m.drawcoastlines(color='grey')


cities = {'Churchill': (58.7684, 94.1650),
          'Halifax': (44.6488, 63.5752), 
          "Laxgalts'ap": (55.0313, 129.5750),
          "St John's": (47.5615, 52.7126), 
          'Tuktoyaktuk': (69.4454, 133.0342), 
          'Vancouver': (49.2827, 123.1207) }

for city in cities.items():
        coordi=city[1]
        lat=coordi[0]
        lon=-1*coordi[1]
        x, y = m(lon, lat)
        plt.plot(x, y, 'o', markersize=6,color='red')
        plt.annotate(f'{city[0]}',xy=(x,y),xytext=(x-100000,y+150000),  fontsize=10)

prescript = "/Geodynamics/sea-level/Data/"  
fig.savefig(f'{prescript}cities_map.jpg', dpi=90, bbox_inches='tight', transparent=True)


