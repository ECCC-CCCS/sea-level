# -*- coding: utf-8 -*-
"""
Created on Wed Dec 22 17:23:20 2021

3.	Figures showing projected global sea-level rise for the medium confidence and
    for the low-confidence projections to 2150.  
    (note there are 5 medium confidence (1.9, 2.6, 4.5, 7.0, and 8.5) and three 
    low-confidence (2.6, 4.5, and 8.5).  We can’t show all 8, plus confidence envelopes) 
    on one figure.  Maybe two panels?  We may eventually decide on 3 medium-confidence
    (2.6, 4.5, and 8.5) plus one low-confidence (8.5?  4.5?) for the final figure.
4.	Figure showing projected global sea-level rise for the low-confidence to 2300.

@author: VanVlietL
"""

import pandas as pd
import xarray as xr
import netCDF4 as nc
import numpy as np
import glob
from tqdm import tqdm

import matplotlib.pyplot as plt
import matplotlib.cm as cm
import matplotlib as mpl
#import cmocean as cmo
import matplotlib.lines as mlines
from colormap import rgb2hex
from matplotlib import rc



rc('font',**{'family':'sans-serif','sans-serif':['Helvetica']})

def truncate_colormap(cmap, minval=0.0, maxval=1.0, n=100):
    import matplotlib.colors as colors
    new_cmap = colors.LinearSegmentedColormap.from_list(
        'trunc({n},{a:.2f},{b:.2f})'.format(n=cmap.name, a=minval, b=maxval),
        cmap(np.linspace(minval, maxval, n)))
    return new_cmap

#%% Get all low and medium confidence GLOBAL data

def prep(ds):
   scenario =  ds.encoding['source'].split('_')[-4]
   confidence = ds.encoding['source'].split('_')[-3]
   ds = ds.assign_coords(SSP=f'{confidence}_{scenario}').expand_dims('SSP')                                                   
   return ds

# medium confidence
prescript = "/Geodynamics/sea-level/Data/IPCC_AR6_slp_global/AR6_Projections/Global/"
names = glob.glob(prescript + '/*/*/total_ssp*values.nc')

alldat = xr.open_mfdataset(names, preprocess=prep).sea_level_change.squeeze() / 1000

#%% Plot figures w confidence envelopes

prescript = "/Geodynamics/sea-level/Data/"

spp_col = {'low_ssp126': (0, 52, 102), 
          'low_ssp245': (244, 122, 0), 
          'low_ssp585': (153, 0, 2),
         # 'medium_ssp119': 'mediumseagreen', 
          'medium_ssp126': (0, 52, 102), 
          'medium_ssp245': (244, 122, 0), 
         # 'medium_ssp370': 'tomato',
          'medium_ssp585': (153, 0, 2)
           }

ssp_col_shad =  {'medium_ssp126': (67,147,195), 
                 'medium_ssp245': (146,197,222), 
                 'medium_ssp585': (252,209,197),
                 'low_ssp126': (67,147,195), 
                 'low_ssp245': (146,197,222), 
                 'low_ssp585': (252,209,197),
                 }



def p5_standard(da, spec, ssps):
    ax = fig.add_subplot(r, c, spec)
   
    cspec = 0
    for ssp in ssps: # ['medium_ssp585', 'medium_ssp245', 'medium_ssp126']: #ssps
        # get data
        low = da.sel(quantiles=0.05, SSP=ssp).values
        top = da.sel(quantiles=0.95, SSP=ssp).values
        years = da.years.values
    
        # plot data   
        co = rgb2hex(*spp_col[ssp])
        if ssp.split('_')[0] == 'low': 
            ls = 'dashed'
            ##ax.plot(years, low, ls='dotted', color=co, alpha=1)
            ##ax.plot(years, top, ls='dotted', color=co, alpha=1)
        else: 
            if ssp =="medium_ssp585":
                ##low_ssp126=low
                ls = 'solid'
            # ax.fill_between(years, low, top, color='white')  
                ##ax.plot(years, low, color=co, alpha=1)
                ##ax.plot(years, top, color=co, alpha=1)      
                ax.fill_between(years, low, top, color=rgb2hex(*ssp_col_shad[ssp]),alpha=0.5) 
            elif ssp =="medium_ssp126":
                
                 ##ax.fill_between(years, low_ssp126,top , color=rgb2hex(*ssp_col_shad[ssp]),alpha=0.5) 
                 ##ax.fill_between(years,  low,low_ssp126, color=rgb2hex(*ssp_col_shad[ssp]),alpha=0.5) 
                ##ax.plot(years, low, color=co, alpha=1)
                ##ax.plot(years, top, color=co, alpha=1)
                ax.fill_between(years,  low,top, color=rgb2hex(*ssp_col_shad[ssp]),alpha=0.3)


    
    for ssp in ssps: # ['medium_ssp585', 'medium_ssp245', 'medium_ssp126']: #ssps
        if ssp.split('_')[0] == 'low': ls = 'dotted'    
        else: ls = 'solid'
        co = rgb2hex(*spp_col[ssp])
        if ssp.split('_')[0] == 'medium':
            middle = da.sel(quantiles=0.50, SSP=ssp).values

            # midd=middle[0]

            # p1=[2005,0]
            # p2=[2020,midd]
            # xx=[p1[0],p2[0]]
            # yy=[p1[1],p2[1]]

            if ssp[-3]=='5':
                
                ax.plot(years, middle, label=f'Very high emissions SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]} median',
                        color=co, linewidth=2, linestyle=ls)
                ##ax.plot(xx,yy ,  color=co, linewidth=2)
            elif ssp[-3]=='2':
                ax.plot(years, middle, label=f'Intermediate emissions SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]} median',
                        color=co, linewidth=2, linestyle=ls)
                ##ax.plot(xx,yy ,  color=co, linewidth=2)
            elif ssp[-3]=='1':
                ax.plot(years, middle, label=f'Low emissions SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]} median',
                        color=co, linewidth=2, linestyle=ls)
                ##ax.plot(xx,yy ,  color=co, linewidth=2)
        elif ssp.split('_')[0] == 'low':
            fifthpercentile=da.sel(quantiles=0.05, SSP=ssp).values
            eightythree = da.sel(quantiles=0.83, SSP=ssp).values

            # midd=middle[0]

            # p1=[2005,0]
            # p2=[2020,midd]
            # xx=[p1[0],p2[0]]
            # yy=[p1[1],p2[1]]
            ax.plot(years, fifthpercentile, label=f'Low-confidence 5th percentile SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]}',
                   color='#007500', linewidth=1, linestyle=ls)
            ax.plot(years, eightythree, label=f'Low-probability, high-impact storyline SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]}',
                    color='#B8B8B8', linewidth=1, linestyle=ls)
            ##ax.plot(xx,yy ,  color=co, linewidth=2, linestyle=ls)
        cspec = cspec + 1 
        
    # formatting
    #ax.set_title(ssps, fontsize=16, fontweight='bold', pad=8)
    if (spec == 1) or (spec == 3) or (spec == 5):
        ax.set_ylabel('Global Sea Level (m)', fontsize=16, labelpad=3)
    ax.set_xlabel('Year', fontsize=16, labelpad=3)       
    ax.set_ylim(0, 2)
    ax.set_xlim(2020, 2150)
    ax.set_xticks(np.arange(2020,2160,10))
    ax.set_xticklabels(np.arange(2020,2160,10),rotation = 20)
    ax.grid(which='major', axis='y')
    ax.legend(loc=2)

    #rnge = mlines.Line2D([], [], color='None', marker='s', markeredgecolor="maroon", markerfacecolor='maroon', alpha=0.3, markersize=10, label="5-95th percentile")
    ##line = mlines.Line2D([], [], color=co, label="Med. confid. 50th percentile", linewidth=1)
    ##rnge = mlines.Line2D([], [], color=rgb2hex(*ssp_col_shad[ssp]), linewidth=8, label="Med. confid. 5-95th percentile")
    ##line1 = mlines.Line2D([], [], color=co, label="Low confid. 50th percentile", linestyle='dashed', linewidth=1)
    ##rnge1 = mlines.Line2D([], [], color=co, linewidth=1, label="low-probability, high-impact storyline", linestyle='dotted')


    
    ax.plot([], [], color=rgb2hex(*ssp_col_shad['medium_ssp585']),alpha=0.5, linewidth=8, label="5-95th percentile")
    ##ax.plot([], [], color=rgb2hex(*ssp_col_shad['medium_ssp126']),alpha=0.3, linewidth=8, label="Med. confid. 5-95th percentile")
    first_legend = plt.legend(loc=2)
    ax.add_artist(first_legend)


    ##legend1 = ax.legend(handles=[line, rnge,line1, rnge1], loc=1, fontsize=12)
   ## ax.add_artist(legend1)

    spec = spec + 1    
    return spec

variations = [
    list(spp_col.keys())[::-1],
    ['medium_ssp585',
     'medium_ssp370',
     'medium_ssp245',
     'medium_ssp126',
     'medium_ssp119',
     'low_ssp585'],
    ['medium_ssp585',
     'medium_ssp245',
     'medium_ssp126',
     'low_ssp585']
    ]
'''
# set up figure
fig, ax = plt.subplots(figsize=(10,18))
plt.axis('Off')
spec = 1 # set location of first plot
r, c = 3, 1 # rows, columns
#fs1, fp1 = 14, 3

for ssps in variations:
    spec = p5_standard(alldat.sel(years=slice(2020,2155)), spec, ssps)
        
fig.suptitle('Projected global sea level change under different SSP scenarios, y-axis=6m',
             y=0.91, fontsize=15, fontweight='bold')
    '''
#fig.savefig(f'{prescript}AR6_global_progression_6m.jpg', dpi=90, bbox_inches='tight', transparent=True)

# set up figure
fig, ax = plt.subplots(figsize=(10,6))
plt.axis('Off')
spec = 1 # set location of first plot
r, c = 1, 1 # rows, columns

spec = p5_standard(alldat.sel(years=slice(2020,2165)), spec, variations[-1])
fig.savefig(f'{prescript}AR6_global_progression_2150_low-probability.jpg', dpi=90, bbox_inches='tight', transparent=True)

#%%

fs1 = 12
fp1 = 16

def p5_standard(da, spec, ssps):
    ax = fig.add_subplot(r, c, spec)
    
    cspec = 0
    for ssp in ssps: # ['medium_ssp585', 'medium_ssp245', 'medium_ssp126']: #ssps
        # get data
        low = da.sel(quantiles=0.05, SSP=ssp).values
        top = da.sel(quantiles=0.95, SSP=ssp).values
        years = da.years.values
    
        # plot data   
        co = rgb2hex(*spp_col[ssp])
        ##if ssp.split('_')[0] == 'low': 
            ##ax.fill_between(years, low, top, color=rgb2hex(*ssp_col_shad[ssp])) 
#            ax.plot(years, low, ls='dotted', color=co, alpha=1)
 #           ax.plot(years, top, ls='dotted', color=co, alpha=1)
        ##else: pass
           # ax.fill_between(years, low, top, color='white')        
           # ax.fill_between(years, low, top, color=rgb2hex(*ssp_col_shad[ssp])) 
    for ssp in ssps: # ['medium_ssp585', 'medium_ssp245', 'medium_ssp126']: #ssps
        

        if ssp.split('_')[0] == 'low': ls = 'dotted'    
        else: ls = 'solid'
        co = rgb2hex(*spp_col[ssp])
        if ssp.split('_')[0] == 'medium':
            middle = da.sel(quantiles=0.50, SSP=ssp).values
            if ssp[-3]=='5':
                ax.plot([], [],color='w', label=f'Medium confidence')
                ax.plot(years, middle, label=f'Very high emissions SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]} median',
                        color=co, linewidth=2, linestyle=ls)
            elif ssp[-3]=='2':
                ax.plot(years, middle, label=f'Intermediate emissions SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]} median',
                        color=co, linewidth=2, linestyle=ls)
            elif ssp[-3]=='1':
                ax.plot(years, middle, label=f'Low emissions SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]} median',
                        color=co, linewidth=2, linestyle=ls)
        elif ssp.split('_')[0] == 'low':
            middle = da.sel(quantiles=0.50, SSP=ssp).values
            eightythree = da.sel(quantiles=0.83, SSP=ssp).values
            if ssp[-3]=='5':
                ##middle = da.sel(quantiles=0.5, SSP=ssp).values
                ##eightythree = da.sel(quantiles=0.83, SSP=ssp).values
                ax.plot([], [],color='w', label=f'Low confidence')
                ax.plot(years, middle, label=f'Very high emissions SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]} median',
                    color=co, linewidth=2.25, linestyle=ls)
                ax.plot(years, eightythree, 
                    color=co, linewidth=1, linestyle='dashed')
            elif ssp[-3]=='2':
                ax.plot(years, middle, label=f'Intermediate emissions SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]} median',
                        color=co, linewidth=2.25, linestyle=ls)
                ax.plot(years, eightythree, 
                    color=co, linewidth=1, linestyle='dashed')
            elif ssp[-3]=='1':
                ax.plot(years, middle, label=f'Low emissions SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]} median',
                        color=co, linewidth=2.25, linestyle=ls)
                ax.plot(years, eightythree, 
                    color=co, linewidth=1, linestyle='dashed')
               
        ##middle = da.sel(quantiles=0.50, SSP=ssp).values
       ## ax.plot(years, middle, label=f'{ssp.split("_")[0]} SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]}',
               ## color=co, linewidth=2, linestyle=ls)
    
        cspec = cspec + 1 
        
    # formatting
    #ax.set_title(ssps, fontsize=16, fontweight='bold', pad=8)
    if (spec == 1) or (spec == 3) or (spec == 5):
        ax.set_ylabel('Global Sea Level (m)', fontsize=fs1, labelpad=fp1)
    ax.set_xlabel('Year', fontsize=fs1, labelpad=fp1)       
    ax.set_ylim(0, 18)
    ax.set_xlim(2020, 2300)
 #   ax.set_xticks(np.arange(2020,2160,10))
 #   ax.set_xticklabels(np.arange(2020,2160,10),rotation = 20)
    ax.grid(which='major', axis='y')
    ax.legend(loc=2)
    
    #rnge = mlines.Line2D([], [], color='None', marker='s', markeredgecolor="maroon", markerfacecolor='maroon', alpha=0.3, markersize=10, label="5-95th percentile")
    ##line = mlines.Line2D([], [], color=co, label="Med. confid. 50th percentile", linewidth=1)
    ##rnge = mlines.Line2D([], [], color=rgb2hex(*ssp_col_shad[ssp]), linewidth=8, label="Low confid. 5-95th percentile")
    ##line1 = mlines.Line2D([], [], color=co, label="Low confid. 50th percentile", linestyle='dashed', linewidth=1)
   # rnge1 = mlines.Line2D([], [], color='maroon', linewidth=1, label="Low confid. 5-95th percentile", linestyle='dotted')
    ax.plot([], [], color=rgb2hex(*spp_col['low_ssp585']), linewidth=1, linestyle='dashed',label=f'Low confidence 83rd percentile SSP5-8.5')
    ax.plot([], [], color=rgb2hex(*spp_col['low_ssp245']), linewidth=1, linestyle='dashed',label=f'Low confidence 83rd percentile SSP2-4.5')
    ax.plot([], [], color=rgb2hex(*spp_col['low_ssp126']), linewidth=1, linestyle='dashed',label=f'Low confidence 83rd percentile SSP1-2.6')
    first_legend = plt.legend(loc=2)
    ax.add_artist(first_legend)

    ##legend1 = ax.legend(handles=[line, line1, rnge], loc=1, fontsize=12)
    ##ax.add_artist(legend1)

    spec = spec + 1    
    return spec

variations = [
    list(spp_col.keys())[::-1],
    ['medium_ssp585',
     'medium_ssp245',
     'medium_ssp126',
     'low_ssp585',
     'low_ssp245',
     'low_ssp126'],
    ['low_ssp585',
     'low_ssp245',
     'low_ssp126']
    ]


# set up figure
fig, ax = plt.subplots(figsize=(10,18))
plt.axis('Off')

spec = 1 # set location of first plot
r, c = 3, 1 # rows, columns
#fs1, fp1 = 14, 3

for ssps in variations:
    spec = p5_standard(alldat, spec, ssps)
        
fig.suptitle('Projected global sea level change under different SSP scenarios to 2300',
             y=0.91, fontsize=15, fontweight='bold')
    
#fig.savefig(f'{prescript}AR6_global_progression_low_2300.jpg', dpi=90, bbox_inches='tight', transparent=True)

fig, ax = plt.subplots(figsize=(10,6))
plt.axis('Off')
spec = 1 # set location of first plot
r, c = 1, 1 # rows, columns
#fs1, fp1 = 14, 3


spec = p5_standard(alldat, spec, variations[-2])

#Plotting vertical line and text box
plt.axvline(x=2150,color='k',alpha=0.3)
##ax.text(0.7,0.7,'Projections are low-confidence \nbeyond 2150. \n\nThe projection extends above \n15 m for the storyline.')
ax.text(0.5,0.8,'Projections are low-confidence \nbeyond 2150.')
ax.annotate('Low-probability,\nhigh-impact storyline \nSSP5-8.5',xy=(0.75, 0.63),xytext=(0.8,0.45),arrowprops = dict(
    arrowstyle = '->'))
#ax.text(0.9,0.5,'lll')
#fig.suptitle('Projected global sea level change under different SSP scenarios to 2300',
#             y=0.91, fontsize=15, fontweight='bold')
    
fig.savefig(f'{prescript}AR6_global_progression_2300_83percentile.jpg', dpi=90, bbox_inches='tight', transparent=True)


#%%%
  
   

alldat.sel(quantiles=0.5, years=slice(2020, 2155)).plot.line(hue='SSP')
