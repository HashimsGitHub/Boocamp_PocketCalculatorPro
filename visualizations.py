"""Reusable figures; no Notebook or Streamlit UI dependencies."""
import math as m
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from threading import RLock
from calculations import G, cos, sin, pos, series, projectile

# Matplotlib has process-global state; guard it across user sessions.
PLOT_LOCK = RLock()
PLOT_OPTIONS = [
    "Sine, cosine and tangent", "Trigonometric surface", "Paraboloid",
    "Gaussian", "Ripple", "Saddle", "Peaks", "Torus", "Sphere", "Cone", "Cylinder", "3D projectile",
]

def canvas(title,xlabel='',ylabel=''):
    fig,ax=plt.subplots(figsize=(6,3.8),layout='constrained')
    ax.set(title=title,xlabel=xlabel,ylabel=ylabel)
    ax.grid(alpha=.25)
    return fig,ax
def formula_plot(info):
    p=info['plot']; v=info['inputs']; result=info['result']
    if not p: return None
    if p=='motion':
        fig,axes=plt.subplots(3,1,figsize=(6,7),layout='constrained')
        t=np.linspace(0,v['t'],100)
        for ax,y,name,unit in zip(axes,[v['u']*t+.5*v['a']*t*t,v['u']+v['a']*t,np.full_like(t,v['a'])],['Displacement','Velocity','Acceleration'],['m','m/s','m/s²']):
            ax.plot(t,y); ax.set(xlabel='Time (s)',ylabel=unit,title=name); ax.grid(alpha=.25)
        return fig
    if p in ('unit_circle','triangle'):
        fig,ax=canvas('Unit circle' if p=='unit_circle' else 'Right triangle','x','y')
        a=v['a']; h=v.get('h',1); X=h*cos(a); Y=h*sin(a)
        if p=='unit_circle':
            t=np.linspace(0,2*m.pi,300); ax.plot(np.cos(t),np.sin(t)); ax.axhline(0,color='gray',lw=.7); ax.axvline(0,color='gray',lw=.7)
        ax.plot([0,X,X,0],[0,0,Y,0],'o-',color='teal')
        ax.annotate(f'{a:g}°',(0,0),xytext=(6,8),textcoords='offset points')
        ax.set_aspect('equal'); return fig
    if p=='projectile':
        fig,ax=canvas('Projectile trajectory','Distance (m)','Height (m)')
        t=np.linspace(0,result['flight time (s)'],150)
        ax.plot(v['v']*cos(v['a'])*t,v['v']*sin(v['a'])*t-.5*G*t*t,color='teal')
        ax.set_ylim(bottom=0); return fig
    if p in ('linear','quadratic','integral','tangent','simultaneous'):
        fig,ax=canvas('Equation graph','x','y')
        center=-v['b']/(2*v['a']) if p in ('quadratic','integral','tangent') and v['a']!=0 else 0
        lo=min(center-5,v.get('l',0),v.get('p',0)); hi=max(center+5,v.get('h',0),v.get('p',0))
        if p=='simultaneous': lo=min(-5,result['x']-1); hi=max(5,result['x']+1)
        t=np.linspace(lo,hi,300)
        if p=='simultaneous':
            for a,b,c in [(v['a'],v['b'],v['c']),(v['d'],v['e'],v['f'])]:
                if b: ax.plot(t,(c-a*t)/b,label=f'{a:g}x+{b:g}y={c:g}')
                elif a: ax.axvline(c/a,label=f'x={c/a:g}')
            ax.scatter(result['x'],result['y'],color='red'); ax.legend()
        else:
            y=v['a']*t+v['b'] if p=='linear' else v['a']*t*t+v['b']*t+v['c']
            ax.plot(t,y)
            if p=='integral':
                z=np.linspace(v['l'],v['h'],200); ax.fill_between(z,0,v['a']*z*z+v['b']*z+v['c'],alpha=.25)
            if p=='tangent':
                z=v['p']; f=v['a']*z*z+v['b']*z+v['c']; ax.plot(t,f+result['gradient']*(t-z),'--'); ax.scatter(z,f)
        ax.axhline(0,color='gray',lw=.7); ax.axvline(0,color='gray',lw=.7); return fig
    if p=='ohm':
        fig,ax=canvas('Ohm law','Current (A)','Voltage (V)')
        i=np.linspace(0,max(1,abs(v.get('i',v.get('v',1)/v['r'])))*1.5,100)
        ax.plot(i,i*v['r']); return fig
    if p=='wave':
        fig,ax=canvas('Wave','Time (s)','Amplitude')
        t=np.linspace(0,3/v['f'],300); ax.plot(t,np.sin(2*m.pi*v['f']*t)); return fig
    if p=='histogram':
        fig,axes=plt.subplots(1,2,figsize=(7,3.5),layout='constrained')
        a=series(v['text']); axes[0].hist(a,bins='auto',color='teal'); axes[0].set(title='Histogram',xlabel='Value',ylabel='Count')
        axes[1].boxplot(a); axes[1].set(title='Box plot',ylabel='Value'); return fig
    if p=='regression':
        fig,ax=canvas('Linear regression','x','y')
        a,b=series(v['x']),series(v['y']); t=np.linspace(min(a),max(a),100)
        ax.scatter(a,b); ax.plot(t,result['slope']*t+result['intercept']); return fig
    return None

def trig_plot(amplitude=1,frequency=1):
    fig,ax=canvas('Trigonometric functions','Angle (rad)','Amplitude')
    t=np.linspace(-2*m.pi,2*m.pi,1000)
    ax.plot(t,amplitude*np.sin(frequency*t),label='sin')
    ax.plot(t,amplitude*np.cos(frequency*t),label='cos')
    z=frequency*t
    tangent=amplitude*np.tan(z)
    # Mask discontinuities to avoid connecting across asymptotes.
    tangent[np.abs(np.cos(z))<.08]=np.nan
    ax.plot(t,tangent,label='tan',alpha=.6); ax.set_ylim(-4*max(1,amplitude),4*max(1,amplitude)); ax.legend()
    return fig

def surface(kind='Trigonometric surface',scale=1,frequency=1,interactive=True):
    pos(scale,frequency)
    t=np.linspace(-3,3,72); X,Y=np.meshgrid(t,t)
    if kind=='Trigonometric surface': Z=scale*np.sin(frequency*X)*np.cos(frequency*Y)
    elif kind=='Paraboloid': Z=scale*(X**2+Y**2)
    elif kind=='Gaussian': Z=scale*np.exp(-frequency*(X**2+Y**2))
    elif kind=='Ripple':
        r=np.hypot(X,Y); Z=scale*np.cos(2*frequency*r)*np.exp(-.25*r)
    elif kind=='Saddle': Z=scale*(X**2-Y**2)/3
    elif kind=='Peaks':
        Z=scale*(3*(1-X)**2*np.exp(-X**2-(Y+1)**2)-10*(X/5-X**3-Y**5)*np.exp(-X**2-Y**2)-np.exp(-(X+1)**2-Y**2)/3)/3
    elif kind=='Torus':
        u,w=np.meshgrid(np.linspace(0,2*m.pi,96),np.linspace(0,2*m.pi,64))
        X=(2*scale+.8*scale*np.cos(w))*np.cos(u); Y=(2*scale+.8*scale*np.cos(w))*np.sin(u); Z=.8*scale*np.sin(w)
    elif kind in ('Sphere','Cone','Cylinder'):
        u,w=np.meshgrid(np.linspace(0,2*m.pi,72),np.linspace(0,1,48))
        if kind=='Sphere':
            X=scale*np.sin(m.pi*w)*np.cos(u); Y=scale*np.sin(m.pi*w)*np.sin(u); Z=scale*np.cos(m.pi*w)
        elif kind=='Cone':
            X=scale*w*np.cos(u); Y=scale*w*np.sin(u); Z=scale*(1-w)*2
        else:
            X=scale*np.cos(u); Y=scale*np.sin(u); Z=scale*2*w
    else: raise ValueError('Unknown surface.')
    if interactive and go is not None:
        fig=go.Figure(go.Surface(x=X,y=Y,z=Z,colorscale='Turbo',lighting=dict(ambient=.65,diffuse=.6,specular=.08,roughness=.8,fresnel=.05),contours=dict(z=dict(show=True,usecolormap=True,project_z=True))))
        fig.update_layout(title=kind,autosize=True,height=420,margin=dict(l=0,r=0,t=45,b=0),scene=dict(aspectmode='data',xaxis_title='x',yaxis_title='y',zaxis_title='z'))
    else:
        fig=plt.figure(figsize=(6,4)); ax=fig.add_subplot(projection='3d'); ax.plot_surface(X,Y,Z,cmap='turbo'); ax.set(title=kind,xlabel='x',ylabel='y',zlabel='z')
    return fig
def projectile_3d(speed=20,elevation=45,azimuth=35,interactive=True):
    values=projectile(speed,elevation); t=np.linspace(0,values['flight time (s)'],120)
    d=speed*cos(elevation)*t; X=d*cos(azimuth); Y=d*sin(azimuth); Z=speed*sin(elevation)*t-.5*G*t*t
    if interactive and go is not None:
        fig=go.Figure(go.Scatter3d(x=X,y=Y,z=Z,mode='lines',line=dict(width=8,color=Z,colorscale='Turbo')))
        fig.update_layout(title='3D projectile trajectory',height=420,margin=dict(l=0,r=0,t=40,b=0),scene=dict(aspectmode='data',xaxis_title='East (m)',yaxis_title='North (m)',zaxis_title='Height (m)'))
    else:
        fig=plt.figure(figsize=(6,4)); ax=fig.add_subplot(projection='3d'); ax.plot(X,Y,Z); ax.set(xlabel='East (m)',ylabel='North (m)',zlabel='Height (m)')
    return fig

