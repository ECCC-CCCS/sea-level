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

#%% AR5 data preparation rcp8.5
with open('D:/Geodynamics/sea-level/Data/AR5_Global/AR5/rcp85_summid.txt') as f:
    lines = f.readlines()
    years_mid_rcp85 = [float(line.split(' ')[0]) for line in lines]
    slr_mid_rcp85 = [float(line.split()[1]) for line in lines]
mid_rcp85=slr_mid_rcp85[0]

p1=[1995,0]
p2=[2007,mid_rcp85]
x=[p1[0],p2[0]]
y=[p1[1],p2[1]]
shift_value85=np.interp(2005, x,y)
slr_mid_rcp85=slr_mid_rcp85-shift_value85
x85=[p1[0],p2[0]]
y85=[p1[1]-shift_value85,p2[1]-shift_value85]

with open('D:/Geodynamics/sea-level/Data/AR5_Global/AR5/rcp85_sumupper.txt') as f:
    lines = f.readlines()
    years_top_rcp85 = [float(line.split(' ')[0]) for line in lines]
    slr_top_rcp85 = [float(line.split()[1]) for line in lines]
slr_top_rcp85=slr_top_rcp85-shift_value85

with open('D:/Geodynamics/sea-level/Data/AR5_Global/AR5/rcp85_sumlower.txt') as f:
    lines = f.readlines()
    years_low_rcp85 = [float(line.split(' ')[0]) for line in lines]
    slr_low_rcp85 = [float(line.split()[1]) for line in lines]
slr_low_rcp85=slr_low_rcp85-shift_value85

#%% AR5 data preparation rcp2.6
with open('D:/Geodynamics/sea-level/Data/AR5_Global/AR5/rcp26_summid.txt') as f:
    lines = f.readlines()
    years_mid_rcp26 = [float(line.split(' ')[0]) for line in lines]
    slr_mid_rcp26 = [float(line.split()[1]) for line in lines]
mid_rcp26=slr_mid_rcp26[0]

p1=[1995,0]
p2=[2007,mid_rcp26]
x=[p1[0],p2[0]]
y=[p1[1],p2[1]]
shift_value26=np.interp(2005, x,y)
slr_mid_rcp26=slr_mid_rcp26-shift_value26
x26=[p1[0],p2[0]]
y26=[p1[1]-shift_value26,p2[1]-shift_value26]

with open('D:/Geodynamics/sea-level/Data/AR5_Global/AR5/rcp26_sumupper.txt') as f:
    lines = f.readlines()
    years_top_rcp26 = [float(line.split(' ')[0]) for line in lines]
    slr_top_rcp26 = [float(line.split()[1]) for line in lines]
slr_top_rcp26=slr_top_rcp26-shift_value26

with open('D:/Geodynamics/sea-level/Data/AR5_Global/AR5/rcp26_sumlower.txt') as f:
    lines = f.readlines()
    years_low_rcp26 = [float(line.split(' ')[0]) for line in lines]
    slr_low_rcp26 = [float(line.split()[1]) for line in lines]
slr_low_rcp26=slr_low_rcp26-shift_value26

#%%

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

colors =  [(255, 165, 0), #orange
           (255, 165, 0),
           (0, 128, 0),#green
           (0, 128, 0)]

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
                ax.fill_between(years, low, top, color=rgb2hex(*colors[0]),alpha=0.3) 
            


    
    for ssp in ssps: # ['medium_ssp585', 'medium_ssp245', 'medium_ssp126']: #ssps
        if ssp.split('_')[0] == 'low': ls = 'dotted'    
        else: ls = 'solid'
        co = rgb2hex(*spp_col[ssp])
        if ssp.split('_')[0] == 'medium':
            middle = da.sel(quantiles=0.50, SSP=ssp).values

            midd=middle[0]

            p1=[2005,0]
            p2=[2020,midd]
            xx=[p1[0],p2[0]]
            yy=[p1[1],p2[1]]

            if ssp[-3]=='5':
                ax.plot(years, middle, label=f'AR6- SSP5-8.5',
                        color=rgb2hex(*colors[0]), linewidth=2, linestyle=ls)

                
               
                ax.plot(xx,yy , color=rgb2hex(*colors[0]), linewidth=2)
            elif ssp[-3]=='2':
                ax.plot(years, middle, label=f'Intermediate emissions SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]} median',
                        color=co, linewidth=2, linestyle=ls)
                ##ax.plot(xx,yy ,  color=co, linewidth=2)
            elif ssp[-3]=='1':
                ax.plot(years, middle, label=f'Low emissions SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]} median',
                        color=co, linewidth=2, linestyle=ls)
                ##ax.plot(xx,yy ,  color=co, linewidth=2)
        elif ssp.split('_')[0] == 'low':
            middle = da.sel(quantiles=0.83, SSP=ssp).values

            midd=middle[0]

            p1=[2005,0]
            p2=[2020,midd]
            xx=[p1[0],p2[0]]
            yy=[p1[1],p2[1]]

            ax.plot(years, middle, label=f'Low-probability, high-impact storyline SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]}',
                    color=co, linewidth=2, linestyle=ls)
            ax.plot(xx,yy ,  color=co, linewidth=2, linestyle=ls)
        cspec = cspec + 1 
        
    # formatting
    #ax.set_title(ssps, fontsize=16, fontweight='bold', pad=8)
    if (spec == 1) or (spec == 3) or (spec == 5):
        ax.set_ylabel('Global Sea Level (m)', fontsize=16, labelpad=3)
    ax.set_xlabel('Year', fontsize=16, labelpad=3)       
    ax.set_ylim(-0.2,1.5)
    ax.set_xlim(1990, 2100)
    ax.set_xticks(np.arange(1990,2110,10))
    ax.set_xticklabels(np.arange(1990,2110,10),rotation = 20)
    ax.grid(which='major', axis='y')
    ax.legend(loc=2)


    ax.plot(years_mid_rcp85, slr_mid_rcp85, label=f'AR5- RCP8.5',color=rgb2hex(*colors[2]), linewidth=2)
    ax.fill_between(years_mid_rcp85, slr_low_rcp85, slr_top_rcp85,color=rgb2hex(*colors[2]),alpha=0.3) 
    ax.plot([], [], color=rgb2hex(*colors[2]),alpha=0.3, linewidth=8, label="5-95th percentile")



    ax.plot(x85,y85 ,  color=rgb2hex(*colors[2]), linewidth=2)
    # p1=[1995,0]
    # p2=[2005,0]
    # p3=[2007,mid_rcp85]
    # x1=[p1[0],p2[0]]
    # y1=[p1[1],p2[1]]
    # x2=[p2[0],p3[0]]
    # y2=[p2[1],p3[1]]
    # ax.plot(x1,y1 ,  color=rgb2hex(*colors[2]), linewidth=2)
    # ax.plot(x2,y2 ,  color=rgb2hex(*colors[2]), linewidth=2)
  
   



    first_legend = plt.legend(loc=2,fontsize=14)
    ax.add_artist(first_legend)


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
    ['medium_ssp585']
    ]


# set up figure
fig, ax = plt.subplots(figsize=(10,6))
plt.axis('Off')
spec = 1 # set location of first plot
r, c = 1, 1 # rows, columns

spec = p5_standard(alldat.sel(years=slice(1990,2115)), spec, variations[-1])
fig.savefig(f'{prescript}AR5_RCP85_AR6_SSP85_global_progression_2100_AR5shifted.jpg', dpi=90, bbox_inches='tight', transparent=True)



#%% Plot figures w confidence envelopes RCP2.6

prescript = "/Geodynamics/sea-level/Data/"

colors =  [(255, 165, 0), #orange
           (255, 165, 0),
           (0, 128, 0),#green
           (0, 128, 0)]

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
                ax.fill_between(years, low, top, color=rgb2hex(*colors[0]),alpha=0.3) 
            elif ssp =="medium_ssp126":
                
                 ##ax.fill_between(years, low_ssp126,top , color=rgb2hex(*ssp_col_shad[ssp]),alpha=0.5) 
                 ##ax.fill_between(years,  low,low_ssp126, color=rgb2hex(*ssp_col_shad[ssp]),alpha=0.5) 
                ##ax.plot(years, low, color=co, alpha=1)
                ##ax.plot(years, top, color=co, alpha=1)
                ax.fill_between(years,  low,top, color=rgb2hex(*colors[0]),alpha=0.3)


    
    for ssp in ssps: # ['medium_ssp585', 'medium_ssp245', 'medium_ssp126']: #ssps
        if ssp.split('_')[0] == 'low': ls = 'dotted'    
        else: ls = 'solid'
        co = rgb2hex(*spp_col[ssp])
        if ssp.split('_')[0] == 'medium':
            middle = da.sel(quantiles=0.50, SSP=ssp).values

            midd=middle[0]

            p1=[2005,0]
            p2=[2020,midd]
            xx=[p1[0],p2[0]]
            yy=[p1[1],p2[1]]

            if ssp[-3]=='5':
                ax.plot(years, middle, label=f'AR6- SSP5-8.5',
                        color=rgb2hex(*colors[0]), linewidth=2, linestyle=ls)

                
               
                ax.plot(xx,yy , color=rgb2hex(*colors[0]), linewidth=2)
            elif ssp[-3]=='2':
                ax.plot(years, middle, label=f'Intermediate emissions SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]} median',
                        color=co, linewidth=2, linestyle=ls)
                ##ax.plot(xx,yy ,  color=co, linewidth=2)
            elif ssp[-3]=='1':
                ax.plot(years, middle, label=f'AR6- SSP1-2.6',
                        color=rgb2hex(*colors[0]), linewidth=2, linestyle=ls)
                ax.plot(xx,yy , color=rgb2hex(*colors[0]), linewidth=2)
                ##ax.plot(xx,yy ,  color=co, linewidth=2)
        elif ssp.split('_')[0] == 'low':
            middle = da.sel(quantiles=0.83, SSP=ssp).values

            midd=middle[0]

            p1=[2005,0]
            p2=[2020,midd]
            xx=[p1[0],p2[0]]
            yy=[p1[1],p2[1]]

            ax.plot(years, middle, label=f'Low-probability, high-impact storyline SSP{ssp[-3]}-{ssp[-2]}.{ssp[-1]}',
                    color=co, linewidth=2, linestyle=ls)
            ax.plot(xx,yy ,  color=co, linewidth=2, linestyle=ls)
        cspec = cspec + 1 
        
    # formatting
    #ax.set_title(ssps, fontsize=16, fontweight='bold', pad=8)
    if (spec == 1) or (spec == 3) or (spec == 5):
        ax.set_ylabel('Global Sea Level (m)', fontsize=16, labelpad=3)
    ax.set_xlabel('Year', fontsize=16, labelpad=3)       
    ax.set_ylim(-0.2,1.5)
    ax.set_xlim(1990, 2100)
    ax.set_xticks(np.arange(1990,2110,10))
    ax.set_xticklabels(np.arange(1990,2110,10),rotation = 20)
    ax.grid(which='major', axis='y')
    ax.legend(loc=2)


    ax.plot(years_mid_rcp26, slr_mid_rcp26, label=f'AR5- RCP2.6',color=rgb2hex(*colors[2]), linewidth=2)
    ax.fill_between(years_mid_rcp26, slr_low_rcp26, slr_top_rcp26,color=rgb2hex(*colors[2]),alpha=0.3) 
    ax.plot([], [], color=rgb2hex(*colors[2]),alpha=0.3, linewidth=8, label="5-95th percentile")



    ax.plot(x26,y26 ,  color=rgb2hex(*colors[2]), linewidth=2)

    # p1=[1995,0]
    # p2=[2005,0]
    # p3=[2007,mid_rcp85]
    # x1=[p1[0],p2[0]]
    # y1=[p1[1],p2[1]]
    # x2=[p2[0],p3[0]]
    # y2=[p2[1],p3[1]]
    # ax.plot(x1,y1 ,  color=rgb2hex(*colors[2]), linewidth=2)
    # ax.plot(x2,y2 ,  color=rgb2hex(*colors[2]), linewidth=2)
    
   



    first_legend = plt.legend(loc=2,fontsize=14)
    ax.add_artist(first_legend)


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
    ['medium_ssp126']
    ]


# set up figure
fig, ax = plt.subplots(figsize=(10,6))
plt.axis('Off')
spec = 1 # set location of first plot
r, c = 1, 1 # rows, columns

spec = p5_standard(alldat.sel(years=slice(1990,2115)), spec, variations[-1])
fig.savefig(f'{prescript}AR5_RCP26_AR6_SSP26_global_progression_2100_AR5shifted.jpg', dpi=90, bbox_inches='tight', transparent=True)