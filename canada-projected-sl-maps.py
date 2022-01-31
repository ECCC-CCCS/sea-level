# -*- coding: utf-8 -*-
"""
Created on Thu Dec 23 13:38:02 2021

@author: VanVlietL
"""

# -*- coding: utf-8 -*-
"""
Created on Wed Dec 22 17:23:20 2021

1.	National map of projected relative sea level at 2100 for SSP5-8.5 (95th percentile)
2.	National maps of projected RSL at 2150 for 2.6, 4.5, and 8.5 (we need to see these for discussion)
    (provide median and 95th percentile)

Edited to use IPCC color maps from https://www.ipcc.ch/site/assets/uploads/2019/04/IPCC-visual-style-guide.pdf

@author: VanVlietL
"""
import numpy as np
import glob
import xarray as xr
import matplotlib.pyplot as plt
import matplotlib as mpl
import cartopy.crs as ccrs
import cartopy
import geopandas as gpd
import rioxarray
from shapely.geometry import mapping
from colormap import rgb2hex
 
def truncate_colormap(cmap, minval=0.0, maxval=1.0, n=100):
    import matplotlib.colors as colors
    new_cmap = colors.LinearSegmentedColormap.from_list(
        'trunc({n},{a:.2f},{b:.2f})'.format(n=cmap.name, a=minval, b=maxval),
        cmap(np.linspace(minval, maxval, n)))
    return new_cmap

#%% Get data

# function to add SSP and decade (taken from file name) as dimensions to data files when loaded
def prep(ds):
   year = ds.encoding["source"][-7:-3]
   ds = ds.assign_coords(decade=year).expand_dims('decade')
   scenario =  ds.encoding["source"][-14:-8] # ds.encoding['source'] allows you to access file name
   ds = ds.assign_coords(SSP=f'{confidence}_{scenario}').expand_dims('SSP')   
   return ds

# medium confidence
confidence = 'medium'
prescript = "/Users/VanVlietL/Documents/Sea Level/AR6_GeodeticVertical/"
names = glob.glob(prescript + confidence + '/*/*nc')
alldat = xr.open_mfdataset(names, preprocess=prep)

#%% Mask data using rioxarray and geopandas
# source: https://gis.stackexchange.com/questions/354782/masking-netcdf-time-series-data-from-shapefile-using-python/354798#354798

alldat.rio.set_spatial_dims(x_dim="Lon", y_dim="Lat", inplace=True)
alldat.rio.write_crs("epsg:4326", inplace=True)
ocean_clip = gpd.read_file('/Users/VanVlietL/Documents/Sea Level/mask_projected/mask_projected.shp')#, crs="epsg:4326")
can_clip = gpd.read_file('/Users/VanVlietL/Documents/Sea Level/CAN_US_GREEN/CAN_US_GREEN.shp', crs="epsg:4326")

# need to reverse lon for clipping to work
lon = alldat.Lon - 360
alldat['Lon'] = lon

# clipped
clipped1 = alldat.rio.clip(ocean_clip.geometry.apply(mapping), ocean_clip.crs, drop=False)
clipped = clipped1.rio.clip(can_clip.geometry.apply(mapping), can_clip.crs, invert=True, drop=False)

# clipped.Sea_Levels[0,0,0].plot() # test plot

#%% color maps

# from IPCC: https://www.ipcc.ch/site/assets/uploads/2019/04/IPCC-visual-style-guide.pdf
cmaplist9 = [(178, 24, 43), # RGB codes from IPCC 
             (214, 96, 77),
             (244, 165, 130),
             (253, 219, 199),
             (247, 247, 247),
             (209, 229, 240),
             (146, 197, 222),
             (67, 147, 195),
             (33, 102, 172)]
cmaplist9.reverse()
cmaplist9 =[rgb2hex(*i) for i in cmaplist9] # convert to hex codes
cmap9 = mpl.colors.LinearSegmentedColormap.from_list('Custom cmap', cmaplist9, len(cmaplist9)) # create custom colormap

cmaplist10 = [(103, 0, 31), # RGB codes from IPCC 
              (178, 24, 43), # RGB codes from IPCC 
              (214, 96, 77),
              (244, 165, 130),
              (253, 219, 199),
              (209, 229, 240),
              (146, 197, 222),
              (67, 147, 195),
              (33, 102, 172),
              (5, 48, 97)]
cmaplist10.reverse()
cmaplist10 =[rgb2hex(*i) for i in cmaplist10] # convert to hex codes
cmap10 = mpl.colors.LinearSegmentedColormap.from_list('Custom cmap', cmaplist10, len(cmaplist10)) # create custom colormap

#%% PLot 
land_50m = cartopy.feature.NaturalEarthFeature('physical', 'land', '50m',
                                               edgecolor='face',
                                               facecolor='lightgrey')
coast_50m = cartopy.feature.NaturalEarthFeature('physical', 'coastlines', '50m', 
                                                edgecolour='black')

# updated to match NRCan (details from Connor)
lambert = ccrs.LambertConformal(central_longitude=-96, #-91.5, 
                                central_latitude=40, #45.0,
                                false_easting=0.0,
                                false_northing=0.0, 
                                standard_parallels = (20, 60))# (49, 77))


# create custom make function figure, to allow for cleaner code later
def makefig(pltdata, spec, vmin=None, vmax=None, cmap=cmaplist10, color='grey', ind_cb=False, title=None):
    try: ax = fig.add_subplot(gs[spec], projection=lambert)
    except NameError: ax = fig.add_subplot(111, projection=lambert)
    
    if vmin == None:
        vmin = 0.5 #pltdata.Sea_Levels.min().values
    if vmax == None:
        vmax = np.round(pltdata.Sea_Levels.max().values, 1)
    
    # define the bins based on lenght of colormap and vmin, vmax
    bnds = np.linspace(0, vmax, 6) # six is half the length of the cmaplist, plus one for the outer bound
    bounds = np.concatenate([-bnds[::-1][-3:-1], bnds])
    
    im = ax.contourf(pltdata.Lon, pltdata.Lat, pltdata.Sea_Levels,  
                     levels=bounds, colors=cmaplist10[-7:], extend='both',
                     transform=ccrs.PlateCarree()) 
    
   # ax.contour(pltdata.Lon, pltdata.Lat, pltdata.Sea_Levels, levels=[-100, 0, 100], transform=ccrs.PlateCarree()) 
    
    if ind_cb == True: fig.colorbar(im, shrink=0.8) # color bar for each panel
    
    ax.gridlines(crs=ccrs.PlateCarree(), draw_labels=False, linewidth=2, 
                 color='darkgray', alpha=0.3, linestyle='--', zorder=4) #zorder defines order in which element in plotted 
    ax.set_extent([219, 310, 42, 83], crs=ccrs.PlateCarree()) 
    ax.coastlines(resolution='50m', linewidth=1, color='black', zorder=3)
    #ax.add_feature(land_50m, zorder=2)
    ax.set_aspect('equal')
    #ax.add_feature(coast_50m, zorder=3)
    #ax.add_feature(cartopy.feature.GSHHSFeature(edgecolor='k', resolution='50m'), zorder=3)
    if title is not None: 
        ax.set_title(title, fontsize=14, fontweight='bold')
    spec = spec + 1
    return spec, im

#%% Make figurse with 5, 50, and 95th percentiles. One for 2100, one for 2150

find_lim1 = clipped.where(clipped.Cumulative_Probability.isin([0.05, 0.50, 0.95]), drop=True)
find_lim = find_lim1.where(find_lim1.SSP.isin(['medium_ssp585','medium_ssp245','medium_ssp126']), drop=True)

for yr in ['2100', '2150']:
        
    fig, ax = plt.subplots(figsize=(20, 14))
    plt.axis('Off')
    r, c = 4, 4
    widths = [0.05, 1, 1, 1]
    heights = [0.1, 1, 1, 1]
    gs = fig.add_gridspec(nrows=r, ncols=c, width_ratios=widths, height_ratios=heights,
                          hspace=0.01, wspace=0.01)
    spec = 1
    ax = fig.add_subplot(gs[spec])
    plt.axis('off')
    ax.text(0.5, 0.5, '5th percentile', fontsize=20, fontweight='bold', ha='center', va='center')
    spec = spec + 1
    ax = fig.add_subplot(gs[spec])
    plt.axis('off')
    ax.text(0.5, 0.5, 'Median', fontsize=20, fontweight='bold', ha='center', va='center')
    spec = spec + 1
    ax = fig.add_subplot(gs[spec])
    plt.axis('off')
    ax.text(0.5, 0.5, '95th percentile', fontsize=20, fontweight='bold', ha='center', va='center')
    spec = spec + 1
    
    for ssp in ['medium_ssp585','medium_ssp245','medium_ssp126']:
    
        dat = clipped.sel(SSP=ssp, decade=yr)
        
        ax = fig.add_subplot(gs[spec])
        plt.axis('off')
        ax.text(0.5, 0.5, f'SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]}', #ssp.split("_")[0]}
                rotation='vertical', fontsize=20, fontweight='bold', ha='center', va='center')
        spec = spec + 1
        
        #vmin, vmax = None, None 
        vmin = np.round(find_lim.sel(decade=yr).Sea_Levels.min().values, 1)
        vmax = np.round(find_lim.sel(decade=yr).Sea_Levels.max().values, 1)
        
        cl = 'lightgrey'
        spec, im = makefig(dat.sel(Cumulative_Probability=0.05), spec, vmin, vmax, color=cl)
        spec, im = makefig(dat.sel(Cumulative_Probability=0.50), spec, vmin, vmax, color=cl)
        spec, im = makefig(dat.sel(Cumulative_Probability=0.95), spec, vmin, vmax, color=cl)
    
    fig.suptitle(yr + ' medium confidence scenarios', fontsize=24, y=0.925, fontweight='bold')
    
    cbar_ax = fig.add_axes([0.91, 0.15, 0.015, 0.755]) # [x0, y0, width, height]
    fig.colorbar(im, format='%.2f', cax=cbar_ax) # add colorbar and round legend number to 2 decimal places
    
    fig.savefig(f'{prescript}rsl_ssp_median_5_95_{yr}.jpg', dpi=120, bbox_inches='tight', transparent=True)
 
#%% Make individual figures with the spefified confidence level and year

def ind_plot(cumulative_probability, title, year='2100', ssp='medium_ssp245', vmin=None, vmax=None, cl='lightgrey'):  
    
    dat = clipped.sel(SSP=ssp, decade=year, Cumulative_Probability=cumulative_probability)
    
    spec, im = makefig(dat, 1, vmin, vmax, color=cl, ind_cb=True, title=title)

    fig.savefig(f'{prescript}rsl_{ssp}_{year}_{cumulative_probability}.jpg', dpi=120, bbox_inches='tight', transparent=True)
    return spec

fig, ax = plt.subplots(figsize=(12,8))
plt.axis('Off') 
ind_plot(0.95, '2100: Intermediate emissions (SSP2-4.5), 95th percentile',
         '2100', ssp='medium_ssp245', vmin=None, vmax=None)

fig, ax = plt.subplots(figsize=(12,8))
plt.axis('Off') 
ind_plot(0.95, '2100: Very high emissions (SSP5-8.5), 95th percentile',
         '2100', ssp='medium_ssp585', vmin=None, vmax=None)

fig, ax = plt.subplots(figsize=(12,8))
plt.axis('Off') 
ind_plot(0.50, '2100: Intermediate emissions (SSP2-4.5), 50th percentile',
         '2100', ssp='medium_ssp245', vmin=None, vmax=None)
