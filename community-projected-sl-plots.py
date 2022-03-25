# -*- coding: utf-8 -*-
"""
Created on Wed Dec 22 17:23:20 2021

5.	Six-panel(?) figure showing relative sea-level projections for Halifax, Vancouver, Churchill, Tuktoyaktuk, 
    Acadian Peninsula? (community in Nfld?) St John’s?, Laxgalts or other BC indigenous community?  Show projections to 2150 for medium-confidence projections.
6.	Complementary panel showing times of exceedance for these 6 same communities (use 95th, 50th, and 5th for
    a thin bar, and 83rd and 17th for a thick bar).  Do for 2.6, 4.5, and 8.5 medium confidence and also for 8.5 low confidence(? We may iterate).

@author: VanVlietL

"""


#%% Get packages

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

def truncate_colormap(cmap, minval=0.0, maxval=1.0, n=100):
    import matplotlib.colors as colors
    new_cmap = colors.LinearSegmentedColormap.from_list(
        'trunc({n},{a:.2f},{b:.2f})'.format(n=cmap.name, a=minval, b=maxval),
        cmap(np.linspace(minval, maxval, n)))
    return new_cmap

#%% Load all data from MEDIUM CONFIDENCE, SPPS 1.9 2.6 4.5 7.0 8.5, decades 2020 to 2150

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
# alldat = xr.open_mfdataset(names, preprocess=prep)
 
# # low confidence
# confidence = 'low'
# prescript = "/Geodynamics/sea-level/Data/"
# names = glob.glob(prescript + confidence + '/*/*')
# alldat2 = xr.open_mfdataset(names, preprocess=prep)
# alldat2 = alldat2.where(alldat2.decade.isin(alldat.decade),drop=True)

# # Select lat-lons that are closed to those defined for the communities of interest

# # dictionary of cities and locations
# cities = {'Churchill': (58.7684, 94.1650),
#           'Halifax': (44.6488, 63.5752), 
#           "Laxgalts'ap": (55.0313, 129.5750),
#           "St John's": (47.5615, 52.7126), 
#           'Tuktoyaktuk': (69.4454, 133.0342), 
#           'Vancouver': (49.2827, 123.1207) }

# cit_dct = {}

# for city, vals in tqdm(cities.items()):
#     dat1 = alldat.sel(Lat=vals[0], Lon=360-vals[1], method='nearest')
#     dat2 = alldat2.sel(Lat=vals[0], Lon=360-vals[1], method='nearest')
#     dat = xr.merge([dat1, dat2])
#     cit_dct[city] = dat.where(dat.Cumulative_Probability.isin([0.05, 0.17, 0.50, 0.83, 0.95]),drop=True).load()
#     cit_dct[city] = cit_dct[city].Sea_Levels
    
 
# # write data to file
# for city, dat in cit_dct.items():
#     dat.to_netcdf(f'{prescript}summary_data/{city}.nc')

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

prescript = "/Geodynamics/sea-level/Data/"

cities = {'Churchill': (58.7684, 94.1650),
          'Halifax': (44.6488, 63.5752), 
          "Laxgalts'ap": (55.0313, 129.5750),
          "St John's": (47.5615, 52.7126), 
          'Tuktoyaktuk': (69.4454, 133.0342), 
          'Vancouver': (49.2827, 123.1207) }

cit_dct = {}

for city in cities.keys():
    cit_dct[city] = xr.open_dataset(f'{prescript}summary_data/{city}.nc').Sea_Levels


for city in cities.keys():
    cit_dctenhanced[city] = xr.open_dataset(f'D:/Geodynamics/sea-level/Data/cities_enhanced/{city}.nc')

#%% Plot time of exceedence for all cities, 0.5 and 1 m, same page -- BY DECADE

# Function to find where defined level is first exceeded
def id_ex(da, quantile, level): # da=dataset (i.e., city), quantile=quantile of interest, level=sea level
    da = da.sel(Cumulative_Probability=quantile) 
    if city == 'Churchill': # for Churchill, we are interested in sea level fall
        level = -level
        da = da.where(da<=level, drop=True) 
    else: da = da.where(da>=level, drop=True) # drop all values where sea level exceeds level ofinterest
    try: out = da.where(da.decade==da.decade[0], drop=True).decade.astype('int').values # get index (i.e. decade) of first time point remaining (i.e. sea level less than level)
    except IndexError: # if there are not values less than sea level, return upper time bound (required for plotting)
        if quantile == 0.50: out = 2160 
        else: out = 2150
    return out

levels = [0.1, 0.3, 0.5, 1, 1.5, 2]
  
colors = ['maroon','gold','midnightblue'][::-1]
colors2 = ['midnightblue', 'midnightblue', 'gold', 'gold', 'maroon', 'maroon']    

# IPCC colors
colors =  [(0, 52, 102),
           (244, 122, 0), 
           (153, 0, 2),
           (163,73,164)]
colors2 = [(0, 52, 102), (0, 52, 102),
           (112, 160, 205),  (112, 160, 205),
           (153, 0, 2), (153, 0, 2),
           (163,73,164),(163,73,164)]
colors = [rgb2hex(*cc) for cc in colors] # covert to hex codes
colors2 = [rgb2hex(*cc) for cc in colors2]

# define kwargs for 50th percentile points
meanpointprops = dict(marker='o', markeredgecolor='white', markerfacecolor=None, markersize=10)

# intialize figure
fig, ax = plt.subplots(figsize=(16,16))
plt.axis('Off')
r, c = 6, 3
widths = [0.08, 1, 1]
gs = fig.add_gridspec(nrows=r, ncols=c, width_ratios=widths, hspace=0.2, wspace=0.3)
spec = 0 # set location of first plot
fs1, fp1 = 14, 3

for city, dat in cit_dct.items():
    
    ax = fig.add_subplot(gs[spec])
    plt.axis('off')
    ax.text(0.5, 0.5, city, rotation='vertical', fontsize=20, fontweight='bold',
            ha='center', va='center')
    spec = spec + 1
    
    for level in [0.5, 1.0]:
                    
        stats = []
    
        for ssp in ['medium_ssp585', 'medium_ssp245', 'medium_ssp126','low_ssp585']:
            
            # select ssp data
            ssp_dat = dat.sel(SSP=ssp)
            
            # calculate time of emergencye using previously defined function
            vals = {'med': id_ex(ssp_dat, 0.5, level),
                    'q3': id_ex(ssp_dat, 0.17, level), 
                    'q1': id_ex(ssp_dat, 0.83, level), 
                    'whishi': id_ex(ssp_dat, 0.05, level),
                    'whislo': id_ex(ssp_dat, 0.95, level),
                    'mean': id_ex(ssp_dat, 0.5, level),
                    'label': f'SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]}'} # f-string for pretty label
            stats.append(vals)
            
        ax = fig.add_subplot(gs[spec]) 
        bplot = ax.bxp(stats, widths=0.1, medianprops=dict(linestyle=':', linewidth=6),
                       patch_artist=True, 
                       meanprops=meanpointprops, meanline=False, showmeans=True,
                       showfliers=False, vert=False, showcaps=False)
        ax.set_xlim(2020,2150)
       # ax.set_xticks(np.arange(2020,2160,10))
       # ax.set_xticklabels(np.arange(2020,2160,10),rotation = 20)
        ax.grid(which='major', axis='x')
        
        # add headers and legend only for first plots
        if city == 'Churchill': ax.set_title(f'{level} m', fontsize=13, fontweight='bold')
        if spec == 1:
            dot = mlines.Line2D([], [], marker='o', color='w',
                                markerfacecolor=colors[-1], markersize=10, label="50th percentile")
            thkline = mlines.Line2D([], [], color=colors[-1], linewidth=6, label="17-83rd percentile")
            line = mlines.Line2D([], [], color=colors[-1], label="5-95th percentile", linewidth=1)
            legend1 = ax.legend(handles=[line, thkline, dot], loc=2, fontsize=12)
            ax.add_artist(legend1)

        spec = spec + 1
            
        # change colors to those specified above (from IPCC style guide)
        for patch, patch2, color in zip(bplot['boxes'], bplot['means'], colors):
            patch.set_color(color)
            patch2.set_color(color)
    
        for patch, color in zip(bplot['whiskers'], colors2):
            patch.set_color(color)
      
fig.suptitle('Projected time of exceedance of sea level change milestones (rise or fall) \n for '
             'select Canadian cities', y=0.93, fontweight='bold', fontsize=16)

##fig.savefig(f'{prescript}time_of_emergence_0.5_1_all_cities_decade.jpg', dpi=90, bbox_inches='tight', transparent=True)

## updated

#%% Plot time of exceedence for all cities, 0.5 and 1 m, same page -- BY YEAR

# Function to find where defined level is first exceeded
def id_ex(da, quantile, level): # da=dataset (i.e., city), quantile=quantile of interest, level=sea level
    da = da.sel(Cumulative_Probability=quantile) 
    if city == 'Churchill': # for Churchill, we are interested in sea level fall
        level = level
        da = da.where(da>=level, drop=True) 
    else: da = da.where(da>=level, drop=True) # drop all values where sea level exceeds level ofinterest
    try: out = da.where(da.year==da.year[0], drop=True).year.astype('int').values # get index (i.e. year) of first time point remaining (i.e. sea level less than level)
    except IndexError: # if there are not values less than sea level, return upper time bound (required for plotting)
        if quantile == 0.50: out = 2160 
        else: out = 2150
    return out

levels = [0.1, 0.3, 0.5, 1, 1.5, 2]
  
colors = ['maroon','gold','midnightblue'][::-1]
colors2 = ['midnightblue', 'midnightblue', 'gold', 'gold', 'maroon', 'maroon']    

# IPCC colors
colors =  [(153, 0, 2),(0, 52, 102), 
           (112, 160, 205),  
           (153, 0, 2)]
colors2 = [(153, 0, 2), (153, 0, 2),(0, 52, 102), (0, 52, 102), 
           (112, 160, 205),  (112, 160, 205), 
           (153, 0, 2), (153, 0, 2)]
colors = [rgb2hex(*cc) for cc in colors] # covert to hex codes
colors2 = [rgb2hex(*cc) for cc in colors2]

# define kwargs for 50th percentile points
meanpointprops = dict(marker='o', markeredgecolor='white', markerfacecolor=None, markersize=10)

# intialize figure
fig, ax = plt.subplots(figsize=(16,16))
plt.axis('Off')
r, c = 6, 3
widths = [0.08, 1, 1]
gs = fig.add_gridspec(nrows=r, ncols=c, width_ratios=widths, hspace=0.2, wspace=0.3)
spec = 0 # set location of first plot
fs1, fp1 = 14, 3

for city, dat in cit_dct.items():
    
    ax = fig.add_subplot(gs[spec])
    plt.axis('off')
    ax.text(0.5, 0.5, city, rotation='vertical', fontsize=20, fontweight='bold',
            ha='center', va='center')
    spec = spec + 1
    
    for level in [0.5, 1.0]:
                    
        stats = []
    
        for ssp in ['low_ssp585','medium_ssp126', 'medium_ssp245', 'medium_ssp585']:
        ##for ssp in ['low_ssp585']:    
            # select ssp data
            ssp_dat = dat.sel(SSP=ssp)
            ssp_dat['decade'] = range(2020,2151,10)
            ssp_dat_yr = ssp_dat.interp(decade=range(2020,2151), method='linear').rename(decade='year')
            
            # calculate time of emergencye using previously defined function
            if ssp=='low_ssp585':
                vals = {'med': id_ex(ssp_dat_yr, 0.5, level),
                        'q3': id_ex(ssp_dat_yr, 0.17, level), 
                        'q1': id_ex(ssp_dat_yr, 0.83, level), 
                        'whishi': id_ex(ssp_dat_yr, 0.05, level),
                        'whislo': id_ex(ssp_dat_yr, 0.95, level),
                        'mean': id_ex(ssp_dat_yr, 0.5, level),
                        'label': f'LC SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]}'} # f-string for pretty label
            else:
                vals = {'med': id_ex(ssp_dat_yr, 0.5, level),
                        'q3': id_ex(ssp_dat_yr, 0.17, level), 
                        'q1': id_ex(ssp_dat_yr, 0.83, level), 
                        'whishi': id_ex(ssp_dat_yr, 0.05, level),
                        'whislo': id_ex(ssp_dat_yr, 0.95, level),
                        'mean': id_ex(ssp_dat_yr, 0.5, level),
                        'label': f'SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]}'} # f-string for pretty label

            stats.append(vals)
            
        ax = fig.add_subplot(gs[spec]) 
        bplot = ax.bxp(stats, widths=0.1, medianprops=dict(linestyle=':', linewidth=6),
                       patch_artist=True, 
                       meanprops=meanpointprops, meanline=False, showmeans=True,
                       showfliers=False, vert=False, showcaps=False)
        # bplot = ax.bxp(stats, widths=0.04, medianprops=dict(linestyle=':', linewidth=6),
        #                patch_artist=True, 
        #                meanprops=meanpointprops, meanline=False, showmeans=True,
        #                showfliers=False, vert=False, showcaps=False)
        ax.set_xlim(2020,2150)
       # ax.set_xticks(np.arange(2020,2160,10))
       # ax.set_xticklabels(np.arange(2020,2160,10),rotation = 20)
        ax.grid(which='major', axis='x')
        
        # add headers and legend only for first plots
        if city == 'Churchill': ax.set_title(f'{level} m', fontsize=13, fontweight='bold')
        if spec == 1:
            dot = mlines.Line2D([], [], marker='o', color='w',
                                markerfacecolor=colors[-1], markersize=10, label="50th percentile")
            thkline = mlines.Line2D([], [], color=colors[-1], linewidth=6, label="17-83rd percentile")
            line = mlines.Line2D([], [], color=colors[-1], label="5-95th percentile", linewidth=1)
            legend1 = ax.legend(handles=[line, thkline, dot], loc=2, fontsize=12)
            ax.add_artist(legend1)

        spec = spec + 1
            
        # change colors to those specified above (from IPCC style guide)
        for patch, patch2, color in zip(bplot['boxes'], bplot['means'], colors):
            patch.set_color(color)
            patch2.set_color(color)
    
        for patch, color in zip(bplot['whiskers'], colors2):
            patch.set_color(color)

        #horizontal line
        plt.axhline(y=1.5,color='k',alpha=0.3)
      
##fig.suptitle('Projected time of exceedance of sea level change milestones (rise or fall) for '
             ##'select Canadian cities', y=0.93, fontweight='bold', fontsize=16)
fig.savefig(f'{prescript}time_of_exceedance_0.5_1_all_cities_year_with_low_confidence.jpg', dpi=90, bbox_inches='tight', transparent=True)

##fig.savefig(f'{prescript}time_of_exceedance_0.5_1_all_cities_year_low_confidence_only.jpg', dpi=90, bbox_inches='tight', transparent=True)

 ## end   
#%% Progression over time, by city

colors =  [(0, 52, 102),
           (0, 52, 102),
           (244, 122, 0),
           (153, 0, 2)]
colors.reverse()
colors = [rgb2hex(*cc) for cc in colors] # covert to hex codes
ssp_col_shad = [(67,147,195),
                (67,147,195),
                (146,197,222),
                (252,209,197)]
ssp_col_shad.reverse()
ssp_col_shad = [rgb2hex(*cc) for cc in ssp_col_shad]



def p5_standard(da,daaa, spec):
    ax = fig.add_subplot(r, c, spec)
    enhanced_value=daaa.SeaLevel.values
    cspec = 0
    for ssp in ['medium_ssp585', 'medium_ssp245', 'medium_ssp126','low_ssp585']:#da.SSP.values:    
        # get data
        middle = da.sel(Cumulative_Probability=0.50, SSP=ssp).values
        low = da.sel(Cumulative_Probability=0.05, SSP=ssp).values
        top = da.sel(Cumulative_Probability=0.95, SSP=ssp).values
        years = da.decade.values.astype('int')
  
        # plot data
       #ax.fill_between(years, low, top, color='white') 
        if ssp.split('_')[0] == 'low': 
            ls = 'dotted'
        else: 
            ls = 'solid'  


        if ssp ==('medium_ssp585' ) :
            ##low_ssp126=low
            ax.fill_between(years, low, top, color=ssp_col_shad[cspec],alpha=0.5)
            pass
        elif ssp ==('medium_ssp245' ) :
            pass
        elif ssp ==('medium_ssp126' ) :
             
            ##ax.fill_between(years, low_ssp126,top ,color=ssp_col_shad[cspec],alpha=0.3) 
            ##ax.fill_between(years,  low,low_ssp126,color=ssp_col_shad[cspec]) 
           ax.fill_between(years, low, top, color=ssp_col_shad[cspec],alpha=0.3)
        elif ssp ==('low_ssp585' ) :
           pass

        if ssp ==('medium_ssp585' ) :
            ax.plot(years, middle, label=f'Very high emissions SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]}', color=colors[cspec], linewidth=3, linestyle=ls)
        elif ssp ==('medium_ssp245' ) :
            ax.plot(years, middle, label=f'Intermediate emissions SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]}', color=colors[cspec], linewidth=3, linestyle=ls)
        elif ssp ==('medium_ssp126' ) :
            ax.plot(years, middle, label=f'Low emissions SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]}', color=colors[cspec], linewidth=3, linestyle=ls)
        elif ssp ==('low_ssp585' ) :
            middle = da.sel(Cumulative_Probability=0.83, SSP=ssp).values
            middle2 = da.sel(Cumulative_Probability=0.95, SSP=ssp).values
            ax.plot(years, middle, label=f'Low-probability, high-impact storyline SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]}', color='#B8B8B8', linewidth=1.5, linestyle='dashed')
            ##ax.plot([], [],color='w', label=f'Low-probability, high-impact storyline')
            ##ax.plot(years, middle, label=f'83rd percentile (top of likely envelope)', color=colors[cspec], linewidth=1.5, linestyle='dashed')
            ##ax.plot(years, middle2, label=f'95th percentile (top of very likely envelope)', color=colors[cspec], linewidth=2, linestyle='dotted')
            ax.plot(2100,enhanced_value/100,marker="^",markersize=15,markerfacecolor='#008000',markeredgecolor='#008000',label='AR5 enhanced scenario')

        cspec = cspec + 1 
        
    # formatting
    ax.set_title(city, fontsize=16, fontweight='bold', pad=8)
    if (spec == 1) or (spec == 3) or (spec == 5):
        ax.set_ylabel('Relative Sea Level (m)', fontsize=fs1, labelpad=fp1)
    #ax.set_xlabel('Decade', fontsize=fs1, labelpad=fp1)   
    # 
    if  city == 'Churchill':
        vmin = -1.5 #np.nanmin(list(cit_dct.values()))
        vmax = 2 #np.nanmax(list(cit_dct.values()))
    else:
        vmin = -0.5 #np.nanmin(list(cit_dct.values()))
        vmax = 3 #np.nanmax(list(cit_dct.values()))

    ax.set_ylim(vmin, vmax)
    ax.set_xlim(2020, 2150)
    ax.set_xticks(np.arange(2020,2160,10))
    ax.set_xticklabels(np.arange(2020,2160,10),rotation = 20)
    ax.grid(which='major', axis='y')
    ax.legend(loc=2)

    if city == 'Churchill': ax.legend()
    if city == 'Churchill':
        rnge = mlines.Line2D([], [], color='None', marker='s', markeredgecolor=colors[0], markerfacecolor='maroon', alpha=0.3, markersize=10, label="5-95th percentile")
        line = mlines.Line2D([], [], color=colors[0], label="Median", linewidth=3)
        rnge = mlines.Line2D([], [], color=colors[0], alpha=0.15, linewidth=6, label="5-95th percentile")

        first_legend = plt.legend(loc=2)
        ax.add_artist(first_legend)
    
        legend1 = ax.legend(handles=[line, rnge], loc=1, fontsize=12)
        ax.add_artist(legend1)

    #maxes.loc[city, ss] = top.values.max()
    #mins.loc[city, ss] = low.values.min()

    spec = spec + 1    
    return spec

# set up figure
fig, ax = plt.subplots(figsize=(18,16))
plt.axis('Off')
spec = 1 # set location of first plot
r, c = 3, 2 # rows, columns
fs1, fp1 = 14, 3

#mins = pd.DataFrame(index=locations, columns=seasons)
#maxes = pd.DataFrame(index=locations, columns=seasons)

# get max and min and standard uniform cmap to use for all versions

    


for city in cities:
    spec = p5_standard(cit_dct[city],cit_dctenhanced[city], spec)
        
##fig.suptitle('Projected sea level change under different SSP scenarios for select Canadian cities'
             ##'\n AR6 with geodetic vertical', y=0.945, fontsize=15, fontweight='bold')
    
fig.savefig(f'{prescript}AR6_cities_progression_2150.jpg', dpi=90, bbox_inches='tight', transparent=True)

#%%

def id_ex(da, quantile, level): # da=dataset (i.e., city), quantile=quantile of interest, level=sea level
    da = da.sel(Cumulative_Probability=quantile) 
    if city == 'Churchill': # for Churchill, we are interested in sea level fall
        level = -level
        da = da.where(da<=level, drop=True) 
    else: da = da.where(da>=level, drop=True) # drop all values where sea level exceeds level ofinterest
    try: out = da.where(da.year==da.year[0], drop=True).year.astype('int').values # get index (i.e. year) of first time point remaining (i.e. sea level less than level)
    except IndexError: # if there are not values less than sea level, return upper time bound (required for plotting)
        if quantile == 0.50: out = 2160 
        else: out = 2150
    return out

# def id_ex(da, quantile, level):
#     da = da.sel(Cumulative_Probability=quantile)
#     if city == 'Churchill': 
#         level = -level
#         da = da.where(da<=level, drop=True) 
#     else: da = da.where(da>=level, drop=True) 
#     try: out = da.where(da.decade==da.decade[0], drop=True).decade.astype('int').values
#     except IndexError: 
#         if quantile == 0.50: out = 2160
#         else: out = 2150
#     return out

##levels = [0.1, 0.3, 0.5, 1, 1.5, 2]
levels = [ 0.1, 0.3, 0.5, 1]
colors = ['maroon','red','gold','midnightblue', 'mediumseagreen'][::-1]
colors2 = ['mediumseagreen', 'mediumseagreen', 'midnightblue', 'midnightblue',
           'gold', 'gold', 'red', 'red', 'maroon', 'maroon']    
colors = ['maroon','gold','midnightblue'][::-1]
colors2 = ['midnightblue', 'midnightblue', 'gold', 'gold', 'maroon', 'maroon'] 


# IPCC colors
colors =  [(0, 52, 102), 
           (112, 160, 205),  
           (153, 0, 2)]
colors2 = [(0, 52, 102), (0, 52, 102), 
           (112, 160, 205),  (112, 160, 205), 
           (153, 0, 2), (153, 0, 2)]
colors = [rgb2hex(*cc) for cc in colors] # covert to hex codes
colors2 = [rgb2hex(*cc) for cc in colors2]

meanpointprops = dict(marker='o', markeredgecolor='white', markerfacecolor=None, markersize=10)

for city, dat in cit_dct.items():
    
    fig, ax = plt.subplots(figsize=(16,8))
    plt.axis('Off')
    spec = 1 # set location of first plot
    r, c = 2, 2 # rows, columns
    fs1, fp1 = 14, 3
    
    for level in levels:
        
        stats = []
    
        ##for ssp in ['medium_ssp585', 'medium_ssp245', 'medium_ssp126','low_ssp585']:
        for ssp in ['medium_ssp126', 'medium_ssp245', 'medium_ssp585']:    

             # select ssp data
            ssp_dat = dat.sel(SSP=ssp)
            ssp_dat['decade'] = range(2020,2151,10)
            ssp_dat_yr = ssp_dat.interp(decade=range(2020,2151), method='linear').rename(decade='year')


            ##ssp_dat = dat.sel(SSP=ssp)
            
            vals = {'med': id_ex(ssp_dat_yr, 0.5, level),
                    'q3': id_ex(ssp_dat_yr, 0.17, level), 
                    'q1': id_ex(ssp_dat_yr, 0.83, level), 
                    'whishi': id_ex(ssp_dat_yr, 0.05, level),
                    'whislo': id_ex(ssp_dat_yr, 0.95, level),
                    'mean': id_ex(ssp_dat_yr, 0.5, level),
                    'label': f'SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]}'}
            stats.append(vals)
            
        ax = fig.add_subplot(r, c, spec)
        bplot = ax.bxp(stats, widths=0.1, medianprops=dict(linestyle=':', linewidth=6),
                       patch_artist=True, 
                       meanprops=meanpointprops, meanline=False, showmeans=True,
                       showfliers=False, vert=False, showcaps=False)
        ax.set_xlim(2020,2150)
       # ax.set_xticks(np.arange(2020,2160,10))
     #   ax.set_xticklabels(np.arange(2020,2160,10),rotation = 20)
        ax.grid(which='major', axis='x')
        if city=='Churchill':
            ax.set_title(f'-{level} m', fontsize=13, fontweight='bold')
        else:
            ax.set_title(f'{level} m', fontsize=13, fontweight='bold')
        
        if spec == 1:
            dot = mlines.Line2D([], [], marker='o', color='w',
                                markerfacecolor='maroon', markersize=10, label="50th percentile")
            thkline = mlines.Line2D([], [], color='maroon', linewidth=8, label="17-83rd percentile")
            line = mlines.Line2D([], [], color='maroon', label="5-95 percentile", linewidth=1)
            legend1 = ax.legend(handles=[line, thkline, dot], loc=1, fontsize=12)
            ax.add_artist(legend1)
        
        spec = spec + 1
            
        for patch, patch2, color in zip(bplot['boxes'], bplot['means'], colors):
            patch.set_color(color)
            patch2.set_color(color)

        for patch, color in zip(bplot['whiskers'], colors2):
            patch.set_color(color)

        print( '\n',  '\n', city, stats,  level,
              '\n')

    fig.suptitle(city, y=0.95, fontweight='bold', fontsize=fs1)

    ##fig.savefig(f'{prescript}time_of_emergence_{city}_year.jpg', dpi=90, bbox_inches='tight', transparent=True)

#%%


def id_ex(da, quantile, level):
    da = da.sel(Cumulative_Probability=quantile)
    if city == 'Churchill': 
        level = -level
        da = da.where(da<=level, drop=True) 
    else: da = da.where(da>=level, drop=True) 
    try: out = da.where(da.decade==da.decade[0], drop=True).decade.astype('int').values
    except IndexError: 
        if quantile == 0.50: out = 2160
        else: out = 2150
    return out

levels = [0.1, 0.3, 0.5, 1, 1.5, 2]
colors = ['maroon','red','gold','midnightblue', 'mediumseagreen'][::-1]
colors2 = ['mediumseagreen', 'mediumseagreen', 'midnightblue', 'midnightblue',
           'gold', 'gold', 'red', 'red', 'maroon', 'maroon']    
colors = ['maroon','gold','midnightblue'][::-1]
colors2 = ['midnightblue', 'midnightblue', 'gold', 'gold', 'maroon', 'maroon'] 

meanpointprops = dict(marker='o', markeredgecolor='white', markerfacecolor=None, markersize=10)

for level in levels:

    fig, ax = plt.subplots(figsize=(16,15))
    plt.axis('Off')
    spec = 1 # set location of first plot
    r, c = 3, 2 # rows, columns
    fs1, fp1 = 14, 3
    
    for city, dat in cit_dct.items():
                
        stats = []
    
        for ssp in ['medium_ssp126', 'medium_ssp245', 'medium_ssp585']: # dat.SSP.values:
            
            ssp_dat = dat.sel(SSP=ssp)
            
            vals = {'med': id_ex(ssp_dat, 0.5, level),
                    'q3': id_ex(ssp_dat, 0.17, level), 
                    'q1': id_ex(ssp_dat, 0.83, level), 
                    'whishi': id_ex(ssp_dat, 0.05, level),
                    'whislo': id_ex(ssp_dat, 0.95, level),
                    'mean': id_ex(ssp_dat, 0.5, level),
                    'label': f'SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]}'}
            stats.append(vals)
            
        ax = fig.add_subplot(r, c, spec)
        bplot = ax.bxp(stats, widths=0.1, medianprops=dict(linestyle=':', linewidth=6),
                       patch_artist=True, 
                       meanprops=meanpointprops, meanline=False, showmeans=True,
                       showfliers=False, vert=False, showcaps=False)
        ax.set_xlim(2020,2150)
       # ax.set_xticks(np.arange(2020,2160,10))
       # ax.set_xticklabels(np.arange(2020,2160,10),rotation = 20)
        ax.grid(which='major', axis='x')
        
        ax.set_title(f'{city}', fontsize=13, fontweight='bold')
        
        if spec == 1:
            dot = mlines.Line2D([], [], marker='o', color='w',
                                markerfacecolor='maroon', markersize=10, label="50th percentile")
            thkline = mlines.Line2D([], [], color='maroon', linewidth=8, label="17-83rd percentile")
            line = mlines.Line2D([], [], color='maroon', label="5-95 percentile", linewidth=1)
            legend1 = ax.legend(handles=[line, thkline, dot], loc=2, fontsize=12)
            ax.add_artist(legend1)
        
        spec = spec + 1
            
        for patch, patch2, color in zip(bplot['boxes'], bplot['means'], colors):
            patch.set_color(color)
            patch2.set_color(color)
    
        for patch, color in zip(bplot['whiskers'], colors2):
            patch.set_color(color)
      
    fig.suptitle(f'{level} m', y=0.92, fontweight='bold', fontsize=fs1)

#   fig.savefig(f'{prescript}time_of_emergence_{level}_all_cities.jpg', dpi=90, bbox_inches='tight', transparent=True)




#%% Plot time of exceedence for all cities, 0.5 and 1 m, same page -- BY YEAR
##plotting for low confidence only



# Function to find where defined level is first exceeded
def id_ex(da, quantile, level): # da=dataset (i.e., city), quantile=quantile of interest, level=sea level
    da = da.sel(Cumulative_Probability=quantile) 
    if city == 'Churchill': # for Churchill, we are interested in sea level fall
        level = -level
        da = da.where(da<=level, drop=True) 
    else: da = da.where(da>=level, drop=True) # drop all values where sea level exceeds level ofinterest
    try: out = da.where(da.year==da.year[0], drop=True).year.astype('int').values # get index (i.e. year) of first time point remaining (i.e. sea level less than level)
    except IndexError: # if there are not values less than sea level, return upper time bound (required for plotting)
        if quantile == 0.50: out = 2160 
        else: out = 2150
    return out

levels = [0.1, 0.3, 0.5, 1, 1.5, 2]
  
colors = ['maroon','gold','midnightblue'][::-1]
colors2 = ['midnightblue', 'midnightblue', 'gold', 'gold', 'maroon', 'maroon']    

# IPCC colors
colors =  [(153, 0, 2),(0, 52, 102), 
           (112, 160, 205),  
           (153, 0, 2)]
colors2 = [(153, 0, 2), (153, 0, 2),(0, 52, 102), (0, 52, 102), 
           (112, 160, 205),  (112, 160, 205), 
           (153, 0, 2), (153, 0, 2)]
colors = [rgb2hex(*cc) for cc in colors] # covert to hex codes
colors2 = [rgb2hex(*cc) for cc in colors2]

# define kwargs for 50th percentile points
meanpointprops = dict(marker='o', markeredgecolor='white', markerfacecolor=None, markersize=10)

# intialize figure
fig, ax = plt.subplots(figsize=(16,5))
plt.axis('Off')
r, c = 1, 2
##widths = [0.08, 1, 1]
widths = [1, 1]
##gs = fig.add_gridspec(nrows=r, ncols=c, width_ratios=widths, hspace=0.2, wspace=0.3)
##gs = fig.add_gridspec(nrows=r, ncols=c, hspace=0.2, wspace=0.3)
spec = 1 # set location of first plot
fs1, fp1 = 14, 3


for level in [0.5, 1.0]:   
    ##ax = fig.add_subplot(r,c,spec)
    ##plt.axis('off')
    ##ax.text(0.5, 0.5, city, rotation='vertical', fontsize=20, fontweight='bold',
           ## ha='center', va='center')
    ##spec = spec + 1
    bbox=0
    data={}
    for city, dat in cit_dct.items():
                    
        stats = []
        stats2=[]
        listofvals=[]
        for ssp in ['low_ssp585']:
        ##for ssp in ['low_ssp585']:    
            # select ssp data
            ssp_dat = dat.sel(SSP=ssp)
            ssp_dat['decade'] = range(2020,2151,10)
            ssp_dat_yr = ssp_dat.interp(decade=range(2020,2151), method='linear').rename(decade='year')
            
            # calculate time of emergencye using previously defined function

            vals = {'med': id_ex(ssp_dat_yr, 0.5, level),
                    'q3': id_ex(ssp_dat_yr, 0.17, level), 
                    'q1': id_ex(ssp_dat_yr, 0.83, level), 
                    'whishi': id_ex(ssp_dat_yr, 0.05, level),
                    'whislo': id_ex(ssp_dat_yr, 0.95, level),
                    'mean': id_ex(ssp_dat_yr, 0.5, level),
                    'label': f'{city}'} # f-string for pretty label


            stats.append(vals)
        for key,value in vals.items():
            if key=='med' or key=='q3'or key=='q1'or key=='whishi'or key=='whislo'or key=='mean':
                listofvals.append(value)
        data[city]=listofvals
        stats2.append(data)
        ##ax = fig.add_subplot(gs[spec]) 
        ax = fig.add_subplot(r,c,spec)
      
        bplot = ax.bxp(stats, widths=0.1, medianprops=dict(linestyle=':', linewidth=6),
                        patch_artist=True, 
                        meanprops=meanpointprops, meanline=False, showmeans=True,
                        showfliers=False, vert=False, showcaps=False)
    
        
        # bplot = ax.bxp(stats, widths=0.04, medianprops=dict(linestyle=':', linewidth=6),
        #                patch_artist=True, 
        #                meanprops=meanpointprops, meanline=False, showmeans=True,
        #                showfliers=False, vert=False, showcaps=False)
        ax.set_xlim(2020,2150)
        ax.set_ylim(0,6.5)
        #plt.ylim(bbox-2)
        ##bbox=bbox-3
       # ax.set_xticks(np.arange(2020,2160,10))
       # ax.set_xticklabels(np.arange(2020,2160,10),rotation = 20)
        ax.grid(which='major', axis='x')
    
        # add headers and legend only for first plots
        if city == 'Churchill': ax.set_title(f'{level} m', fontsize=13, fontweight='bold')
        if spec == 1:
            dot = mlines.Line2D([], [], marker='o', color='w',
                                markerfacecolor=colors[-1], markersize=10, label="50th percentile")
            thkline = mlines.Line2D([], [], color=colors[-1], linewidth=6, label="17-83rd percentile")
            line = mlines.Line2D([], [], color=colors[-1], label="5-95th percentile", linewidth=1)
            legend1 = ax.legend(handles=[line, thkline, dot], loc=2, fontsize=12)
            ax.add_artist(legend1)

        ##spec = spec + 1
            
        # change colors to those specified above (from IPCC style guide)
        for patch, patch2, color in zip(bplot['boxes'], bplot['means'], colors):
            patch.set_color(color)
            patch2.set_color(color)

        for patch, color in zip(bplot['whiskers'], colors2):
            patch.set_color(color)

            ##bbox=bbox+2
    spec = spec + 1
        #horizontal line
        ##plt.axhline(y=1.5,color='k',alpha=0.3)
      
##fig.suptitle('Projected time of exceedance of sea level change milestones (rise or fall) for '
             ##'select Canadian cities', y=0.93, fontweight='bold', fontsize=16)


#fig.savefig(f'{prescript}time_of_exceedance_0.5_1_all_cities_year_low_confidence_only2.jpg', dpi=90, bbox_inches='tight', transparent=True)

 ## end   

#%% Plot time of exceedence for all cities, 0.5 and 1 m, same page -- BY YEAR
##plotting for low confidence only



# Function to find where defined level is first exceeded
def id_ex(da, quantile, level): # da=dataset (i.e., city), quantile=quantile of interest, level=sea level
    da = da.sel(Cumulative_Probability=quantile) 
    if city == 'Churchill': # for Churchill, we are interested in sea level fall
        level = level
        da = da.where(da>=level, drop=True) 
    else: da = da.where(da>=level, drop=True) # drop all values where sea level exceeds level ofinterest
    try: out = da.where(da.year==da.year[0], drop=True).year.astype('int').values # get index (i.e. year) of first time point remaining (i.e. sea level less than level)
    except IndexError: # if there are not values less than sea level, return upper time bound (required for plotting)
        if quantile == 0.50: out = 2160 
        else: out = 2150
    return out

levels = [0.1, 0.3, 0.5, 1, 1.5, 2]
  
colors = ['maroon','gold','midnightblue'][::-1]
colors2 = ['midnightblue', 'midnightblue', 'gold', 'gold', 'maroon', 'maroon']    

# IPCC colors
colors =  [(153, 0, 2),(153, 0, 2), 
           (153, 0, 2),(153, 0, 2),  
           (153, 0, 2),(153, 0, 2)]
colors2 = [(153, 0, 2), (153, 0, 2),
           (153, 0, 2), (153, 0, 2), 
           (153, 0, 2), (153, 0, 2), 
           (153, 0, 2), (153, 0, 2),
           (153, 0, 2), (153, 0, 2),
           (153, 0, 2), (153, 0, 2)]
colors = [rgb2hex(*cc) for cc in colors] # covert to hex codes
colors2 = [rgb2hex(*cc) for cc in colors2]

# define kwargs for 50th percentile points
meanpointprops = dict(marker='o', markeredgecolor='white', markerfacecolor=None, markersize=10)

# intialize figure
fig, ax = plt.subplots(figsize=(16,5))
plt.axis('Off')
r, c = 1, 2
##widths = [0.08, 1, 1]
widths = [1, 1]
##gs = fig.add_gridspec(nrows=r, ncols=c, width_ratios=widths, hspace=0.2, wspace=0.3)
##gs = fig.add_gridspec(nrows=r, ncols=c, hspace=0.2, wspace=0.3)
spec = 1 # set location of first plot
fs1, fp1 = 14, 3


for level in [0.5, 1.0]:   
    ##ax = fig.add_subplot(r,c,spec)
    ##
    ##ax.text(0.5, 0.5, city, rotation='vertical', fontsize=20, fontweight='bold',
           ## ha='center', va='center')
    ##spec = spec + 1
    ##bbox=6
    stats = []
    for city, dat in cit_dct.items():
                    
       

        for ssp in ['low_ssp585']:
        ##for ssp in ['low_ssp585']:    
            # select ssp data
            ssp_dat = dat.sel(SSP=ssp)
            ssp_dat['decade'] = range(2020,2151,10)
            ssp_dat_yr = ssp_dat.interp(decade=range(2020,2151), method='linear').rename(decade='year')
            
            # calculate time of emergencye using previously defined function

            vals = {'med': id_ex(ssp_dat_yr, 0.5, level),
                    'q3': id_ex(ssp_dat_yr, 0.17, level), 
                    'q1': id_ex(ssp_dat_yr, 0.83, level), 
                    'whishi': id_ex(ssp_dat_yr, 0.05, level),
                    'whislo': id_ex(ssp_dat_yr, 0.95, level),
                    'mean': id_ex(ssp_dat_yr, 0.5, level),
                    'label': f'{city}'} # f-string for pretty label


            stats.append(vals)
        
        ##ax = fig.add_subplot(gs[spec]) 
        

        
        
        
       # plt.ylim()
        
    ax = fig.add_subplot(r,c,spec)
    ax.grid(which='major', axis='x')
    ax.set_xlim(2020,2150)
    stats.reverse()
    #ax.set_ylim()
    bplot = ax.bxp(stats, widths=0.1, medianprops=dict(linestyle=':', linewidth=6),
                    patch_artist=True, 
                    meanprops=meanpointprops, meanline=False, showmeans=True,
                    showfliers=False, vert=False, showcaps=False)

        
        # bplot = ax.bxp(stats, widths=0.04, medianprops=dict(linestyle=':', linewidth=6),
        #                patch_artist=True, 
        #                meanprops=meanpointprops, meanline=False, showmeans=True,
        #                showfliers=False, vert=False, showcaps=False)
    
    
    
    #ax.set_ylim(0,6)
    
 
   
        ##ax.margins(x=0)
        ##bbox=bbox-2
       # ax.set_xticks(np.arange(2020,2160,10))
       # ax.set_xticklabels(np.arange(2020,2160,10),rotation = 20)
    
    
    # add headers and legend only for first plots
    ax.set_title(f'{level} m', fontsize=13, fontweight='bold')
    if spec == 1:
        dot = mlines.Line2D([], [], marker='o', color='w',
                            markerfacecolor=colors[-1], markersize=10, label="50th percentile")
        thkline = mlines.Line2D([], [], color=colors[-1], linewidth=6, label="17-83rd percentile")
        line = mlines.Line2D([], [], color=colors[-1], label="5-95th percentile", linewidth=1)
        legend1 = ax.legend(handles=[line, thkline, dot], loc=2, fontsize=10)
        ax.add_artist(legend1)

        ##spec = spec + 1
            
    # change colors to those specified above (from IPCC style guide)
    for patch, patch2, color in zip(bplot['boxes'], bplot['means'], colors):
        patch.set_color(color)
        patch2.set_color(color)

    for patch, color in zip(bplot['whiskers'], colors2):
        patch.set_color(color)
   

    spec = spec + 1
        #horizontal line
        ##plt.axhline(y=1.5,color='k',alpha=0.3)
      
##fig.suptitle('Projected time of exceedance of sea level change milestones (rise or fall) for '
             ##'select Canadian cities', y=0.93, fontweight='bold', fontsize=16)


fig.savefig(f'{prescript}time_of_exceedance_0.5_1_all_cities_year_low_confidence_only.jpg', dpi=90, bbox_inches='tight', transparent=True)

 ## end   

