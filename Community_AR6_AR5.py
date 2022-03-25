#%% Get packages

from tkinter import SOLID
import pandas as pd
import xarray as xr
import netCDF4 as nc
import numpy as np
import glob
from tqdm import tqdm
from colormap import rgb2hex

import matplotlib.pyplot as plt
import matplotlib.cm as cm
import matplotlib as mpl
#import cmocean as cmo
import matplotlib.lines as mlines


## AR5

alldat = xr.open_dataset("D:/Geodynamics/sea-level/Data/input/Decadal_CMIP5_ensemble-percentiles_allrcps_2006-2100_slr_YS_final.nc")


cities = {'Churchill': (58.7684, 94.1650),
          'Halifax': (44.6488, 63.5752), 
          "Laxgalts'ap": (55.0313, 129.5750),
          "St John's": (47.5615, 52.7126), 
          'Tuktoyaktuk': (69.4454, 133.0342), 
          'Vancouver': (49.2827, 123.1207) }

cit_dct = {}

for city, vals in cities.items():
    
    dat = alldat.sel(lat=vals[0], lon=-1*vals[1], method='nearest')
    
    cit_dct[city] =dat.sel(time=['2006','2010','2020','2030','2040','2050','2060','2070','2080','2090','2100']).load()
    
##write data to file
for city, dat in cit_dct.items():
    dat.to_netcdf(f'D:/Geodynamics/sea-level/Data/cities/{city}.nc')

## AR5 enhanced values

alldatenhanced = xr.open_dataset("D:/Geodynamics/sea-level/Data/input/AR5EnhancedRCP852100.nc")


cities = {'Churchill': (58.7684, 94.1650),
          'Halifax': (44.6488, 63.5752), 
          "Laxgalts'ap": (55.0313, 129.5750),
          "St John's": (47.5615, 52.7126), 
          'Tuktoyaktuk': (69.4454, 133.0342), 
          'Vancouver': (49.2827, 123.1207) }

cit_dctenhanced = {}

for city, vals in cities.items():
    
    datenhanced = alldatenhanced.sel(lat=vals[0], lon=360-vals[1], method='nearest')
    
    cit_dctenhanced[city] =datenhanced.load()
    
##write data to file
for city, datenhanced in cit_dctenhanced.items():
    datenhanced.to_netcdf(f'D:/Geodynamics/sea-level/Data/cities_enhanced/{city}.nc')

#%% Read summary data previously written


cities = {'Churchill': (58.7684, 94.1650),
          'Halifax': (44.6488, 63.5752), 
          "Laxgalts'ap": (55.0313, 129.5750),
          "St John's": (47.5615, 52.7126), 
          'Tuktoyaktuk': (69.4454, 133.0342), 
          'Vancouver': (49.2827, 123.1207) }

cit_dct = {}

for city in cities.keys():
    cit_dct[city] = xr.open_dataset(f'D:/Geodynamics/sea-level/Data/cities/{city}.nc')

for city in cities.keys():
    cit_dctenhanced[city] = xr.open_dataset(f'D:/Geodynamics/sea-level/Data/cities_enhanced/{city}.nc')

#%% Load all data from MEDIUM CONFIDENCE, SPPS 1.9 2.6 4.5 7.0 8.5, decades 2020 to 2150


## AR6
# Preprocess function to assign decade and SSP dimensions based on file name 
# Annoying step. Should combine into larger files before we add to PAVICS or CCCS databases
# def prep(ds):
#    year = ds.encoding["source"][-7:-3]
#    ds = ds.assign_coords(decade=year).expand_dims('decade')
#    scenario =  ds.encoding["source"][-14:-8]
#    ds = ds.assign_coords(SSP=f'{confidence}_{scenario}').expand_dims('SSP')   
#    return ds

# # medium confidence
# confidence = 'medium'
# prescript = "/Geodynamics/sea-level/Data/"
# names = glob.glob(prescript + confidence + '/*/*')
# alldatt = xr.open_mfdataset(names, preprocess=prep)
 
# # low confidence
# confidence = 'low'
# prescript = "/Geodynamics/sea-level/Data/"
# names = glob.glob(prescript + confidence + '/*/*')
# alldatt2 = xr.open_mfdataset(names, preprocess=prep)
# alldatt2 = alldatt2.where(alldatt2.decade.isin(alldatt.decade),drop=True)

# # Select lat-lons that are closed to those defined for the communities of interest

# # dictionary of cities and locations
# citiess = {'Churchill': (58.7684, 94.1650),
#           'Halifax': (44.6488, 63.5752), 
#           "Laxgalts'ap": (55.0313, 129.5750),
#           "St John's": (47.5615, 52.7126), 
#           'Tuktoyaktuk': (69.4454, 133.0342), 
#           'Vancouver': (49.2827, 123.1207) }

# cit_dctt = {}

# for cityy, vals in tqdm(citiess.items()):
#     datt1 = alldatt.sel(Lat=vals[0], Lon=360-vals[1], method='nearest')
#     datt2 = alldatt2.sel(Lat=vals[0], Lon=360-vals[1], method='nearest')
#     datt = xr.merge([datt1, datt2])
#     cit_dctt[cityy] = datt.where(datt.Cumulative_Probability.isin([0.05, 0.17, 0.50, 0.83, 0.95]),drop=True).load()
#     cit_dctt[cityy] = cit_dctt[cityy].Sea_Levels
    
 
# # write data to file
# for cityy, datt in cit_dctt.items():
#     datt.to_netcdf(f'{prescript}summary_data/{cityy}.nc')
#%% Read summary data previously written AR6

prescript = "/Geodynamics/sea-level/Data/"

citiess = {'Churchill': (58.7684, 94.1650),
          'Halifax': (44.6488, 63.5752), 
          "Laxgalts'ap": (55.0313, 129.5750),
          "St John's": (47.5615, 52.7126), 
          'Tuktoyaktuk': (69.4454, 133.0342), 
          'Vancouver': (49.2827, 123.1207) }

cit_dctt = {}

for cityy in citiess.keys():
    cit_dctt[cityy] = xr.open_dataset(f'{prescript}summary_data/{cityy}.nc').Sea_Levels



#%% Progression over time, by city SHIFTED AR5




colors =  [(255, 165, 0), #orange
           (255, 165, 0),
           (0, 128, 0),#green
           (0, 128, 0)]
colors.reverse()
colors = [rgb2hex(*cc) for cc in colors] # covert to hex codes

ssp_col_shad = [(255, 165, 0),
                (255, 165, 0),
                (0, 128, 0),
                (0, 128, 0)]

ssp_col_shad.reverse()
ssp_col_shad = [rgb2hex(*cc) for cc in ssp_col_shad]

def p5_standardd(da,daa,daaa, specc):

    ax = fig.add_subplot(r, c, specc)

  
    #AR5
# # get data
    middle_rcp85 = da.rcp85_slr_p50.values
    low_rcp85 = da.rcp85_slr_p05.values
    top_rcp85 = da.rcp85_slr_p95.values
    years = da.time.dt.year.values
    mid=middle_rcp85[0]
    p1=[1995,0]
    p2=[2006,mid]
    x=[p1[0],p2[0]]
    y=[p1[1],p2[1]]
    shift_value=np.interp(2005, x,y)
    middle_rcp85=middle_rcp85-shift_value
    low_rcp85=low_rcp85-shift_value
    top_rcp85=top_rcp85-shift_value
    x=[p1[0],p2[0]]
    y=[(p1[1]-shift_value)/100,(p2[1]-shift_value)/100]


    ## data for enhanced scenario AR5
    enhanced_value=daaa.SeaLevel.values
    enhanced_value=enhanced_value-shift_value
    # # plot data

    ax.plot(years, middle_rcp85/100, label=f'AR5- RCP8.5', color=colors[0], linewidth=2)
    ax.fill_between(years, low_rcp85/100, top_rcp85/100, color=colors[0],alpha=0.3)
    ax.plot(2100,enhanced_value/100,marker="^",markersize=15,markerfacecolor=colors[0],markeredgecolor=colors[0],label='AR5 enhanced scenario')
    # p1=[1995,0]
    # p2=[2006,(mid/100)]
    # x=[p1[0],p2[0]]
    # y=[p1[1],p2[1]]
    ax.plot(x,y ,  color=colors[0], linewidth=3)

    # p1=[1995,0]
    # p2=[2005,0]
    # p3=[2006,(mid/100)]
    # x1=[p1[0],p2[0]]
    # y1=[p1[1],p2[1]]
    # x2=[p2[0],p3[0]]
    # y2=[p2[1],p3[1]]
    # ax.plot(x1,y1 ,  color=colors[0], linewidth=2)
    # ax.plot(x2,y2 ,  color=colors[0], linewidth=2)

     ##AR6

    
    cspec = 0
    for ssp in ['medium_ssp126','low_ssp126','medium_ssp585','low_ssp585']:#da.SSP.values:    
        # get data
        middle = daa.sel(Cumulative_Probability=0.50, SSP=ssp).values
        low = daa.sel(Cumulative_Probability=0.05, SSP=ssp).values
        top = daa.sel(Cumulative_Probability=0.95, SSP=ssp).values
        years = daa.decade.values.astype('int')

        midd=middle[0]

        p1=[2005,0]
        p2=[2020,midd]
        xx=[p1[0],p2[0]]
        yy=[p1[1],p2[1]]

        # plot data
    #ax.fill_between(years, low, top, color='white') 
        if ssp.split('_')[0] == 'low': 
            ls = 'dotted'
        else: 
            ls = 'solid'  



        if ssp ==('medium_ssp585' ) :
            ax.fill_between(years, low, top, color=ssp_col_shad[2],alpha=0.3)

            ax.plot(years, middle, label=f'AR6- SSP5-8.5', color=colors[2], linewidth=2, linestyle=ls)
            ax.plot(xx,yy ,  color=colors[2], linewidth=2)
        cspec = cspec + 1 
        

    
# formatting
    ax.set_title(city, fontsize=16, fontweight='bold', pad=8)
    if (specc == 1) or (specc == 3) or (specc == 5):
        ax.set_ylabel('Relative Sea Level (m)', fontsize=fs1, labelpad=fp1)
    #ax.set_xlabel('Decade', fontsize=fs1, labelpad=fp1)   
    # 
    if  city == 'Churchill':
        vmin = -1.5 #np.nanmin(list(cit_dct.values()))
        vmax = 1.5 #np.nanmax(list(cit_dct.values()))
    else:
        vmin = -0.25 #np.nanmin(list(cit_dct.values()))
        vmax = 2 #np.nanmax(list(cit_dct.values()))

    ax.set_ylim(vmin, vmax)
    ax.set_xlim(1990, 2150)
    ax.set_xticks(np.arange(1990,2160,10))
    ax.set_xticklabels(np.arange(1990,2160,10),rotation = 20)
    ax.grid(which='major', axis='y')
    ##ax.legend(loc=2)

    if city == 'Churchill': ax.legend()
    if city == 'Churchill':
        rnge = mlines.Line2D([], [], color='None', marker='s', markeredgecolor=colors[0], markerfacecolor='maroon', alpha=0.3, markersize=10, label="5-95th percentile")
        line = mlines.Line2D([], [], color=colors[2], label="Median", linewidth=2)
        rnge = mlines.Line2D([], [], color=colors[2], alpha=0.15, linewidth=6, label="5-95th percentile")

        first_legend = plt.legend(loc=2, fontsize=14)
        ax.add_artist(first_legend)
    
        legend1 = ax.legend(handles=[line, rnge], loc=1, fontsize=14)
        ax.add_artist(legend1)

    #maxes.loc[city, ss] = top.values.max()
    #mins.loc[city, ss] = low.values.min()

    specc = specc + 1    
    return specc



# set up figure
fig, ax = plt.subplots(figsize=(18,16))
##figg, axx = plt.subplots(figsize=(18,16))
plt.axis('Off')
spec = 1 # set location of first plot
specc = 1
r, c = 3, 2 # rows, columns
fs1, fp1 = 14, 3






for city in cities:
    specc = p5_standardd(cit_dct[city],cit_dctt[city],cit_dctenhanced[city], specc) 

prescript = "/Geodynamics/sea-level/Data/"   
  
fig.savefig(f'{prescript}Cities_progression_2100_AR5_RCP85_AR6_SSP85_AR5shifted.jpg', dpi=90, bbox_inches='tight', transparent=True)

#%% Progression over time, by city 




colors =  [(255, 165, 0), #orange
           (255, 165, 0),
           (0, 128, 0),#green
           (0, 128, 0)]
colors.reverse()
colors = [rgb2hex(*cc) for cc in colors] # covert to hex codes

ssp_col_shad = [(255, 165, 0),
                (255, 165, 0),
                (0, 128, 0),
                (0, 128, 0)]

ssp_col_shad.reverse()
ssp_col_shad = [rgb2hex(*cc) for cc in ssp_col_shad]

def p5_standardd(da,daa,daaa, specc):

    ax = fig.add_subplot(r, c, specc)

  
    #AR5
# # get data
    middle_rcp85 = da.rcp85_slr_p50.values
    low_rcp85 = da.rcp85_slr_p05.values
    top_rcp85 = da.rcp85_slr_p95.values
    years = da.time.dt.year.values
    mid=middle_rcp85[0]
    #p1=[1995,0]
    #p2=[2006,mid]
    #x=[p1[0],p2[0]]
    #y=[p1[1],p2[1]]
    #shift_value=np.interp(2005, x,y)
    #middle_rcp85=middle_rcp85-shift_value
    #low_rcp85=low_rcp85-shift_value
    #top_rcp85=top_rcp85-shift_value
    #x=[p1[0],p2[0]]
    #y=[(p1[1]-shift_value)/100,(p2[1]-shift_value)/100]


    ## data for enhanced scenario AR5
    enhanced_value=daaa.SeaLevel.values
    #enhanced_value=enhanced_value-shift_value
    # # plot data

    ax.plot(years, middle_rcp85/100, label=f'AR5- RCP8.5', color=colors[0], linewidth=2)
    ax.fill_between(years, low_rcp85/100, top_rcp85/100, color=colors[0],alpha=0.3)
    ax.plot(2100,enhanced_value/100,marker="^",markersize=15,markerfacecolor=colors[0],markeredgecolor=colors[0],label='AR5 enhanced scenario')
    p1=[1995,0]
    p2=[2006,(mid/100)]
    x=[p1[0],p2[0]]
    y=[p1[1],p2[1]]
    ax.plot(x,y ,  color=colors[0], linewidth=3)

    # p1=[1995,0]
    # p2=[2005,0]
    # p3=[2006,(mid/100)]
    # x1=[p1[0],p2[0]]
    # y1=[p1[1],p2[1]]
    # x2=[p2[0],p3[0]]
    # y2=[p2[1],p3[1]]
    # ax.plot(x1,y1 ,  color=colors[0], linewidth=2)
    # ax.plot(x2,y2 ,  color=colors[0], linewidth=2)

     ##AR6

    
    cspec = 0
    for ssp in ['medium_ssp126','low_ssp126','medium_ssp585','low_ssp585']:#da.SSP.values:    
        # get data
        middle = daa.sel(Cumulative_Probability=0.50, SSP=ssp).values
        low = daa.sel(Cumulative_Probability=0.05, SSP=ssp).values
        top = daa.sel(Cumulative_Probability=0.95, SSP=ssp).values
        years = daa.decade.values.astype('int')

        midd=middle[0]

        p1=[2005,0]
        p2=[2020,midd]
        xx=[p1[0],p2[0]]
        yy=[p1[1],p2[1]]

        # plot data
    #ax.fill_between(years, low, top, color='white') 
        if ssp.split('_')[0] == 'low': 
            ls = 'dotted'
        else: 
            ls = 'solid'  



        if ssp ==('medium_ssp585' ) :
            ax.fill_between(years, low, top, color=ssp_col_shad[2],alpha=0.3)

            ax.plot(years, middle, label=f'AR6- SSP5-8.5', color=colors[2], linewidth=2, linestyle=ls)
            ax.plot(xx,yy ,  color=colors[2], linewidth=2)
        cspec = cspec + 1 
        

    
# formatting
    ax.set_title(city, fontsize=16, fontweight='bold', pad=8)
    if (specc == 1) or (specc == 3) or (specc == 5):
        ax.set_ylabel('Relative Sea Level (m)', fontsize=fs1, labelpad=fp1)
    #ax.set_xlabel('Decade', fontsize=fs1, labelpad=fp1)   
    # 
    if  city == 'Churchill':
        vmin = -1.5 #np.nanmin(list(cit_dct.values()))
        vmax = 1.5 #np.nanmax(list(cit_dct.values()))
    else:
        vmin = -0.25 #np.nanmin(list(cit_dct.values()))
        vmax = 2 #np.nanmax(list(cit_dct.values()))

    ax.set_ylim(vmin, vmax)
    ax.set_xlim(1990, 2150)
    ax.set_xticks(np.arange(1990,2160,10))
    ax.set_xticklabels(np.arange(1990,2160,10),rotation = 20)
    ax.grid(which='major', axis='y')
    ##ax.legend(loc=2)

    if city == 'Churchill': ax.legend()
    if city == 'Churchill':
        rnge = mlines.Line2D([], [], color='None', marker='s', markeredgecolor=colors[0], markerfacecolor='maroon', alpha=0.3, markersize=10, label="5-95th percentile")
        line = mlines.Line2D([], [], color=colors[2], label="Median", linewidth=2)
        rnge = mlines.Line2D([], [], color=colors[2], alpha=0.15, linewidth=6, label="5-95th percentile")

        first_legend = plt.legend(loc=2, fontsize=14)
        ax.add_artist(first_legend)
    
        legend1 = ax.legend(handles=[line, rnge], loc=1, fontsize=14)
        ax.add_artist(legend1)

    #maxes.loc[city, ss] = top.values.max()
    #mins.loc[city, ss] = low.values.min()

    specc = specc + 1    
    return specc



# set up figure
fig, ax = plt.subplots(figsize=(18,16))
##figg, axx = plt.subplots(figsize=(18,16))
plt.axis('Off')
spec = 1 # set location of first plot
specc = 1
r, c = 3, 2 # rows, columns
fs1, fp1 = 14, 3






for city in cities:
    specc = p5_standardd(cit_dct[city],cit_dctt[city],cit_dctenhanced[city], specc) 

prescript = "/Geodynamics/sea-level/Data/"   
  
fig.savefig(f'{prescript}Cities_progression_2100_AR5_RCP85_AR6_SSP85.jpg', dpi=90, bbox_inches='tight', transparent=True)    

#%%RCP2.6

## AR5

# alldat = xr.open_dataset("D:/Geodynamics/sea-level/Data/input/Decadal_CMIP5_ensemble-percentiles_allrcps_2006-2100_slr_YS_final.nc")


# cities = {'Churchill': (58.7684, 94.1650),
#           'Halifax': (44.6488, 63.5752), 
#           "Laxgalts'ap": (55.0313, 129.5750),
#           "St John's": (47.5615, 52.7126), 
#           'Tuktoyaktuk': (69.4454, 133.0342), 
#           'Vancouver': (49.2827, 123.1207) }

# cit_dct = {}

# for city, vals in cities.items():
    
#     dat = alldat.sel(lat=vals[0], lon=-1*vals[1], method='nearest')
    
#     cit_dct[city] =dat.sel(time=['2006','2010','2020','2030','2040','2050','2060','2070','2080','2090','2100']).load()
    
# # write data to file
# for city, dat in cit_dct.items():
#     dat.to_netcdf(f'D:/Geodynamics/sea-level/Data/cities/{city}.nc')



#%% Read summary data previously written AR5


cities = {'Churchill': (58.7684, 94.1650),
          'Halifax': (44.6488, 63.5752), 
          "Laxgalts'ap": (55.0313, 129.5750),
          "St John's": (47.5615, 52.7126), 
          'Tuktoyaktuk': (69.4454, 133.0342), 
          'Vancouver': (49.2827, 123.1207) }

cit_dct = {}

for city in cities.keys():
    cit_dct[city] = xr.open_dataset(f'D:/Geodynamics/sea-level/Data/cities/{city}.nc')

#%% Load all data from MEDIUM CONFIDENCE, SPPS 1.9 2.6 4.5 7.0 8.5, decades 2020 to 2150


## AR6
# Preprocess function to assign decade and SSP dimensions based on file name 
# Annoying step. Should combine into larger files before we add to PAVICS or CCCS databases
# def prep(ds):
#    year = ds.encoding["source"][-7:-3]
#    ds = ds.assign_coords(decade=year).expand_dims('decade')
#    scenario =  ds.encoding["source"][-14:-8]
#    ds = ds.assign_coords(SSP=f'{confidence}_{scenario}').expand_dims('SSP')   
#    return ds

# # medium confidence
# confidence = 'medium'
# prescript = "/Geodynamics/sea-level/Data/"
# names = glob.glob(prescript + confidence + '/*/*')
# alldatt = xr.open_mfdataset(names, preprocess=prep)
 
# # low confidence
# confidence = 'low'
# prescript = "/Geodynamics/sea-level/Data/"
# names = glob.glob(prescript + confidence + '/*/*')
# alldatt2 = xr.open_mfdataset(names, preprocess=prep)
# alldatt2 = alldatt2.where(alldatt2.decade.isin(alldatt.decade),drop=True)

# # Select lat-lons that are closed to those defined for the communities of interest

# # dictionary of cities and locations
# citiess = {'Churchill': (58.7684, 94.1650),
#           'Halifax': (44.6488, 63.5752), 
#           "Laxgalts'ap": (55.0313, 129.5750),
#           "St John's": (47.5615, 52.7126), 
#           'Tuktoyaktuk': (69.4454, 133.0342), 
#           'Vancouver': (49.2827, 123.1207) }

# cit_dctt = {}

# for cityy, valss in tqdm(citiess.items()):
#     datt1 = alldatt.sel(Lat=valss[0], Lon=360-valss[1], method='nearest')
#     datt2 = alldatt2.sel(Lat=valss[0], Lon=360-valss[1], method='nearest')
#     datt = xr.merge([datt1, datt2])
#     cit_dctt[cityy] = datt.where(datt.Cumulative_Probability.isin([0.05, 0.17, 0.50, 0.83, 0.95]),drop=True).load()
#     cit_dctt[cityy] = cit_dctt[cityy].Sea_Levels
    
 
# # write data to file
# for cityy, datt in cit_dctt.items():
#     datt.to_netcdf(f'{prescript}summary_data/{cityy}.nc')

#%% Read summary data previously written AR6

prescript = "/Geodynamics/sea-level/Data/"

citiess = {'Churchill': (58.7684, 94.1650),
          'Halifax': (44.6488, 63.5752), 
          "Laxgalts'ap": (55.0313, 129.5750),
          "St John's": (47.5615, 52.7126), 
          'Tuktoyaktuk': (69.4454, 133.0342), 
          'Vancouver': (49.2827, 123.1207) }

cit_dctt = {}

for cityy in citiess.keys():
    cit_dctt[cityy] = xr.open_dataset(f'{prescript}summary_data/{cityy}.nc').Sea_Levels
#%% Progression over time, by city




colors =  [(255, 165, 0), #orange
           (255, 165, 0),
           (0, 128, 0),#green
           (0, 128, 0)]
colors.reverse()
colors = [rgb2hex(*cc) for cc in colors] # covert to hex codes

ssp_col_shad = [(255, 165, 0),
                (255, 165, 0),
                (0, 128, 0),
                (0, 128, 0)]

ssp_col_shad.reverse()
ssp_col_shad = [rgb2hex(*cc) for cc in ssp_col_shad]

def p5_standard(da,daa, spec):

    ax = fig.add_subplot(r, c, spec)

  
    #AR5
    # get data
    middle_rcp26= da.rcp26_slr_p50.values
    low_rcp26 = da.rcp26_slr_p05.values
    top_rcp26 = da.rcp26_slr_p95.values
    years = da.time.dt.year.values

    mid=middle_rcp26[0]

    p1=[1995,0]
    p2=[2006,mid]
    x=[p1[0],p2[0]]
    y=[p1[1],p2[1]]
    shift_value=np.interp(2005, x,y)
    middle_rcp26=middle_rcp26-shift_value
    low_rcp26=low_rcp26-shift_value
    top_rcp26=top_rcp26-shift_value
    x=[p1[0],p2[0]]
    y=[(p1[1]-shift_value)/100,(p2[1]-shift_value)/100]
    # plot data

    ax.plot(years, middle_rcp26/100, label=f'AR5- RCP2.6', color=colors[0], linewidth=2) 
    ax.fill_between(years, low_rcp26/100, top_rcp26/100,  color=colors[0],alpha=0.3)
    # p1=[1995,0]
    # p2=[2006,(mid/100)]
    # x=[p1[0],p2[0]]
    # y=[p1[1],p2[1]]
    ax.plot(x,y ,  color=colors[0], linewidth=3)
    
    # p1=[1995,0]
    # p2=[2005,0]
    # p3=[2006,(mid/100)]
    # x1=[p1[0],p2[0]]
    # y1=[p1[1],p2[1]]
    # x2=[p2[0],p3[0]]
    # y2=[p2[1],p3[1]]
    # ax.plot(x1,y1 ,  color=colors[0], linewidth=2)
    # ax.plot(x2,y2 ,  color=colors[0], linewidth=2)


     ##AR6

    
    cspec = 0

    for ssp in ['medium_ssp126','medium_ssp585']:#da.SSP.values:    
        # get data
        middle = daa.sel(Cumulative_Probability=0.50, SSP=ssp).values
        low = daa.sel(Cumulative_Probability=0.05, SSP=ssp).values
        top = daa.sel(Cumulative_Probability=0.95, SSP=ssp).values
        years = daa.decade.values.astype('int')
        midd=middle[0]

        p1=[2005,0]
        p2=[2020,midd]
        xx=[p1[0],p2[0]]
        yy=[p1[1],p2[1]]
       
        # plot data
    #ax.fill_between(years, low, top, color='white') 
        # if ssp.split('_')[0] == 'low': 
        #     ls = 'dotted'
        # else: 
        #     ls = 'solid'  


        if ssp ==('medium_ssp126' ) :
        
            ax.fill_between(years, low, top, color=ssp_col_shad[2],alpha=0.3)
            ax.plot(years, middle, label=f'AR6- SSP1-2.6', color=colors[2], linewidth=2, linestyle='solid')
            ax.plot(xx,yy ,  color=colors[2], linewidth=2)
        cspec = cspec + 1 
        

    
# formatting
    ax.set_title(city, fontsize=16, fontweight='bold', pad=8)
    if (spec == 1) or (spec == 3) or (spec == 5):
        ax.set_ylabel('Relative Sea Level (m)', fontsize=fs1, labelpad=fp1)
    #ax.set_xlabel('Decade', fontsize=fs1, labelpad=fp1)   
    # 
    if  city == 'Churchill':
        vmin = -1.5 #np.nanmin(list(cit_dct.values()))
        vmax = 1.5 #np.nanmax(list(cit_dct.values()))
    else:
        vmin = -0.5 #np.nanmin(list(cit_dct.values()))
        vmax = 1.5 #np.nanmax(list(cit_dct.values()))
 
    ax.set_ylim(vmin, vmax)
    ax.set_xlim(1990, 2100)
    ax.set_xticks(np.arange(1990,2110,10))
    ax.set_xticklabels(np.arange(1990,2110,10),rotation = 20)
    ax.grid(which='major', axis='y')
    ##ax.legend(loc=2,fontsize=16)

    if city == 'Churchill': ax.legend()
    if city == 'Churchill':
        rnge = mlines.Line2D([], [], color='None', marker='s', markeredgecolor=colors[0], markerfacecolor='maroon', alpha=0.3, markersize=10, label="5-95th percentile")
        line = mlines.Line2D([], [], color=colors[0], label="Median", linewidth=2)
        rnge = mlines.Line2D([], [], color=colors[0], alpha=0.15, linewidth=6, label="5-95th percentile")

        first_legend = plt.legend(loc=2,fontsize=14)
        ax.add_artist(first_legend)
    
        legend1 = ax.legend(handles=[line, rnge], loc=1, fontsize=14)
        ax.add_artist(legend1)

    #maxes.loc[city, ss] = top.values.max()
    #mins.loc[city, ss] = low.values.min()

    spec = spec + 1    
    return spec

#%%
# set up figure
fig, ax = plt.subplots(figsize=(18,16))
plt.axis('Off')
spec = 1 # set location of first plot
specc = 1
r, c = 3, 2 # rows, columns
fs1, fp1 = 14, 3

for city in cities:
    spec = p5_standard(cit_dct[city],cit_dctt[city], spec) 


prescript = "/Geodynamics/sea-level/Data/"   
fig.savefig(f'{prescript}Cities_progression_2100_AR5_RCP26_AR6_SSP26_AR5shifted.jpg', dpi=90, bbox_inches='tight', transparent=True)  