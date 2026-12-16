"""Reusable STEM calculation functions, converted from the validated Colab notebook v1.1."""


# Calculation engine
import math as m
import numpy as np
import sympy as sp
from collections import defaultdict
G=9.81
GRAV=6.67430e-11
R=8.314462618
registry=defaultdict(dict)

def require(condition,message):
    if not condition: raise ValueError(message)
def pos(*v): require(all(x>0 for x in v),'Values must be positive.')
def nn(*v): require(all(x>=0 for x in v),'Values cannot be negative.')
def div(a,b):
    require(abs(b)>1e-14,'Division by zero or undefined result.')
    return a/b
def integer(n):
    require(float(n).is_integer() and n>=0,'Enter a non-negative whole number.')
    return int(n)
def deg(a): return m.radians(a)
def sin(a): return m.sin(deg(a))
def cos(a): return m.cos(deg(a))
def tan(a): return div(sin(a),cos(a))
def angle(a): require(0<a<180,'Triangle angle must be between 0 and 180°.')
def series(text):
    try: v=[float(x.strip()) for x in str(text).split(',')]
    except ValueError: raise ValueError('Enter comma-separated numbers, e.g. 2, 4, 6.')
    require(len(v)>0 and all(m.isfinite(x) for x in v),'Enter finite numbers.')
    return v
def F(key,label,unit,default,kind='number'):
    return dict(key=key,label=label,unit=unit,default=default,kind=kind)
def add(name,formula,expr,fields,fun,unit='',note='',plot=None):
    registry[S][name]=dict(formula=formula,expression=expr,fields=fields,function=fun,unit=unit,note=note,plot=plot)
def fmt(x):
    if isinstance(x,(float,np.floating)): return f'{x:.8g}'
    if isinstance(x,dict): return '; '.join(f'{k}: {fmt(v)}' for k,v in x.items())
    if isinstance(x,(tuple,list)): return ', '.join(fmt(v) for v in x)
    return str(x)
def calculate(subject,name,**values):
    spec=registry[subject][name]
    inputs={}
    for f in spec['fields']:
        value=values.get(f['key'],f['default'])
        if f['kind']=='number':
            value=float(value)
            require(m.isfinite(value),'Enter finite numbers.')
        inputs[f['key']]=value
    result=spec['function'](**inputs)
    return dict(formula=spec['formula'],substituted=spec['expression'].format(**{k:fmt(v) for k,v in inputs.items()}),
                result=result,unit=spec['unit'],note=spec['note'],inputs=inputs,plot=spec['plot'])

# Trigonometry
S='Trigonometry'
A=[F('a','Angle','°',45)]
B=A+[F('b','Second angle','°',30)]
for name,formula,fun in [('Sine','sin θ',sin),('Cosine','cos θ',cos),('Tangent','sin θ/cos θ',tan),('Secant','1/cos θ',lambda a:div(1,cos(a))),('Cosecant','1/sin θ',lambda a:div(1,sin(a))),('Cotangent','cos θ/sin θ',lambda a:div(cos(a),sin(a)))]:
    add(name,formula,name+'({a}°)',A,fun,note='Angle in degrees.',plot='unit_circle')
for name,fun in [('arcsin',m.asin),('arccos',m.acos),('arctan',m.atan)]:
    add(name,name+'(x)',name+'({x})',[F('x','Ratio','',.5)],lambda x,f=fun:m.degrees(f(x)),'°','Principal angle; arcsin and arccos require −1 ≤ x ≤ 1.')
add('Degrees to radians','rad = θπ/180','{a} × π/180',A,lambda a:m.radians(a),'rad')
add('Radians to degrees','θ = rad × 180/π','{r} × 180/π',[F('r','Angle','rad',m.pi/4)],lambda r:m.degrees(r),'°')
add('Pythagorean identity','sin²θ + cos²θ = 1','sin²({a}°)+cos²({a}°)',A,lambda a:sin(a)**2+cos(a)**2,plot='unit_circle')
add('Secant identity','1+tan²θ=sec²θ','1+tan²({a}°)',A,lambda a:1+tan(a)**2)
add('Cosecant identity','1+cot²θ=csc²θ','1+cot²({a}°)',A,lambda a:1+div(cos(a),sin(a))**2)
for s,label,sign,opposite in [(1,'sum','+','−'),(-1,'difference','−','+')]:
    add('Sine '+label,f'sin(A {sign} B)=sin A cos B {sign} cos A sin B','sin({a}°)cos({b}°) '+sign+' cos({a}°)sin({b}°)',B,lambda a,b,s=s:sin(a)*cos(b)+s*cos(a)*sin(b))
    add('Cosine '+label,f'cos(A {sign} B)=cos A cos B {opposite} sin A sin B','cos({a}°)cos({b}°) '+opposite+' sin({a}°)sin({b}°)',B,lambda a,b,s=s:cos(a)*cos(b)-s*sin(a)*sin(b))
    add('Tangent '+label,f'tan(A {sign} B)=(tan A {sign} tan B)/(1 {opposite} tan A tan B)','(tan({a}°) '+sign+' tan({b}°))/(1 '+opposite+' tan({a}°)tan({b}°))',B,lambda a,b,s=s:div(tan(a)+s*tan(b),1-s*tan(a)*tan(b)))
add('Sine double angle','sin 2θ=2sinθ cosθ','2sin({a}°)cos({a}°)',A,lambda a:2*sin(a)*cos(a))
add('Cosine double angle','cos 2θ=cos²θ−sin²θ','cos²({a}°)−sin²({a}°)',A,lambda a:cos(a)**2-sin(a)**2)
add('Tangent double angle','tan 2θ=2tanθ/(1−tan²θ)','2tan({a}°)/(1−tan²({a}°))',[F('a','Angle','°',30)],lambda a:div(2*tan(a),1-tan(a)**2))
add('Half angle sine','sin²(θ/2)=(1−cosθ)/2','(1−cos({a}°))/2',A,lambda a:(1-cos(a))/2,note='Squared sine; sign depends on quadrant.')
add('Half angle cosine','cos²(θ/2)=(1+cosθ)/2','(1+cos({a}°))/2',A,lambda a:(1+cos(a))/2,note='Squared cosine; sign depends on quadrant.')
add('Half angle tangent','tan(θ/2)','tan({a}°/2)',A,lambda a:tan(a/2))
def triangle(h,a):
    pos(h); require(0<a<90,'Choose an acute angle.')
    return {'opposite (m)':h*sin(a),'adjacent (m)':h*cos(a),'other angle (°)':90-a}
add('Right triangle solver','opp=h sinθ; adj=h cosθ','h={h} m, θ={a}°',[F('h','Hypotenuse','m',10)]+A,triangle,plot='triangle')
def sine_rule(a,A,B):
    pos(a); angle(A); angle(B); require(A+B<180,'Angles must total less than 180°.')
    return a*sin(B)/sin(A)
add('Sine rule','b=a sin B/sin A','{a} sin({B}°)/sin({A}°)',[F('a','Side a','m',5),F('A','Angle opposite a','°',40),F('B','Angle opposite b','°',60)],sine_rule,'m')
def cosine_rule(a,b,C):
    pos(a,b); angle(C); return m.sqrt(max(0,a*a+b*b-2*a*b*cos(C)))
sides=[F('a','Side a','m',5),F('b','Side b','m',7),F('C','Included angle','°',60)]
add('Cosine rule','c=√(a²+b²−2ab cos C)','√({a}²+{b}²−2×{a}×{b}cos({C}°))',sides,cosine_rule,'m')
def area(a,b,C):
    pos(a,b); angle(C); return .5*a*b*sin(C)
add('Triangle area (SAS)','A=½ab sin C','0.5×{a}×{b}×sin({C}°)',sides,area,'m²')
def height(d,a):
    pos(d); require(0<a<90,'Choose an acute angle.'); return d*tan(a)
add('Elevation / depression','h=d tanθ','{d}tan({a}°)',[F('d','Horizontal distance','m',20)]+A,height,'m','Height difference from observer level.')

# Algebra and geometry
S='Algebra and geometry'
abc=[F('a','a','',1),F('b','b','',-5),F('c','c','',6)]
add('Linear equation','ax+b=0; x=−b/a','−({b})/{a}',abc[:2],lambda a,b:div(-b,a),plot='linear')
def quadratic(a,b,c):
    require(a!=0,'a must not be zero.')
    d=b*b-4*a*c; root=complex(d)**.5 if d<0 else m.sqrt(d)
    return {'discriminant':d,'roots':((-b+root)/(2*a),(-b-root)/(2*a))}
add('Quadratic equation','x=(−b±√(b²−4ac))/(2a)','({a})x²+({b})x+({c})=0',abc,quadratic,note='Negative discriminant gives complex roots.',plot='quadratic')
add('Discriminant','D=b²−4ac','({b})²−4×{a}×{c}',abc,lambda a,b,c:b*b-4*a*c)
def simultaneous(a,b,c,d,e,f):
    det=a*e-b*d
    return {'x':div(c*e-b*f,det),'y':div(a*f-c*d,det)}
add('Simultaneous equations','ax+by=c; dx+ey=f','{a}x+{b}y={c}; {d}x+{e}y={f}',[F(k,k,'',v) for k,v in zip('abcdef',[2,1,5,1,-1,1])],simultaneous,note='Unique solutions only.',plot='simultaneous')
def arithmetic(a,d,n):
    n=integer(n); pos(n); return {'nth term':a+(n-1)*d,'sum':n*(2*a+(n-1)*d)/2}
def geometric(a,r,n):
    n=integer(n); pos(n); return {'nth term':a*r**(n-1),'sum':a*n if r==1 else a*(1-r**n)/(1-r)}
add('Arithmetic sequence','aₙ=a+(n−1)d; Sₙ=n(2a+(n−1)d)/2','a={a}, d={d}, n={n}',[F('a','First term','',2),F('d','Difference','',3),F('n','Term','',5)],arithmetic)
add('Geometric sequence','aₙ=arⁿ⁻¹; Sₙ=a(1−rⁿ)/(1−r)','a={a}, r={r}, n={n}',[F('a','First term','',2),F('r','Ratio','',2),F('n','Term','',5)],geometric)
add('Logarithm','log_b(x)','log base {b} of {x}',[F('x','Number','',100),F('b','Base','',10)],lambda x,b:m.log(x,b))
add('Exponent','aⁿ','({a})^({n})',[F('a','Base','',2),F('n','Exponent','',8)],lambda a,n:a**n)
xy=[F('x1','x₁','',1),F('y1','y₁','',2),F('x2','x₂','',4),F('y2','y₂','',6)]
add('Distance between points','d=√((x₂−x₁)²+(y₂−y₁)²)','√(({x2}−{x1})²+({y2}−{y1})²)',xy,lambda x1,y1,x2,y2:m.hypot(x2-x1,y2-y1))
add('Midpoint','((x₁+x₂)/2,(y₁+y₂)/2)','(({x1}+{x2})/2,({y1}+{y2})/2)',xy,lambda x1,y1,x2,y2:((x1+x2)/2,(y1+y2)/2))
add('Gradient','m=(y₂−y₁)/(x₂−x₁)','({y2}−{y1})/({x2}−{x1})',xy,lambda x1,y1,x2,y2:div(y2-y1,x2-x1))
def hyp(a,b): pos(a,b); return m.hypot(a,b)
add('Pythagoras theorem','c=√(a²+b²)','√({a}²+{b}²)',[F('a','Leg a','m',3),F('b','Leg b','m',4)],hyp,'m')
def shape(fun):
    def calc(**v):
        pos(*v.values()); return fun(**v)
    return calc
lwh=[F('l','Length','m',5),F('w','Width','m',3),F('h','Height','m',4)]
rh=[F('r','Radius','m',3),F('h','Height','m',4)]
for name,formula,expr,fields,fun in [
('Rectangle','A=lw; P=2(l+w)','l={l}, w={w}',lwh[:2],lambda l,w:{'area (m²)':l*w,'perimeter (m)':2*(l+w)}),
('Circle','A=πr²; C=2πr','r={r}',rh[:1],lambda r:{'area (m²)':m.pi*r*r,'circumference (m)':2*m.pi*r}),
('Triangle (base/height)','A=bh/2','b={b}, h={h}',[F('b','Base','m',5),lwh[2]],lambda b,h:{'area (m²)':b*h/2}),
('Cuboid','V=lwh; A=2(lw+lh+wh)','l={l}, w={w}, h={h}',lwh,lambda l,w,h:{'volume (m³)':l*w*h,'surface area (m²)':2*(l*w+l*h+w*h)}),
('Sphere','V=4πr³/3; A=4πr²','r={r}',rh[:1],lambda r:{'volume (m³)':4*m.pi*r**3/3,'surface area (m²)':4*m.pi*r*r}),
('Cylinder','V=πr²h; A=2πr(r+h)','r={r}, h={h}',rh,lambda r,h:{'volume (m³)':m.pi*r*r*h,'surface area (m²)':2*m.pi*r*(r+h)}),
('Cone','V=πr²h/3; A=πr(r+√(r²+h²))','r={r}, h={h}',rh,lambda r,h:{'volume (m³)':m.pi*r*r*h/3,'surface area (m²)':m.pi*r*(r+m.hypot(r,h))})]:
    add(name,formula,expr,fields,shape(fun))

# Motion and mechanics
S='Motion and mechanics'
def q(name,formula,expr,items,fun,unit='',note='',plot=None):
    add(name,formula,expr,[F(*i) for i in items],fun,unit,note,plot)
def valid(fun, positive=(), nonnegative=()):
    def calc(**v):
        pos(*(v[k] for k in positive)); nn(*(v[k] for k in nonnegative))
        return fun(**v)
    return calc
D=('d','Distance','m',100); T=('t','Time','s',5); U=('u','Initial velocity','m/s',2)
V=('v','Final velocity','m/s',12); AC=('a','Acceleration','m/s²',2)
M=('mass','Mass','kg',5); H=('h','Height','m',10); FORCE=('f','Force','N',20)
speed=('v','Speed','m/s',10); J=('e','Energy','J',100)
q('Average speed','v=d/t','{d}/{t}',[D,T],valid(lambda d,t:d/t,('t',),('d',)),'m/s')
q('Average velocity','v=Δx/t','{s}/{t}',[('s','Displacement','m',40),T],valid(lambda s,t:s/t,('t',)),'m/s')
q('Acceleration','a=(v−u)/t','({v}−{u})/{t}',[V,U,T],valid(lambda v,u,t:(v-u)/t,('t',)),'m/s²')
q('SUVAT: final velocity','v=u+at','{u}+{a}×{t}',[U,AC,T],valid(lambda u,a,t:u+a*t,nonnegative=('t',)),'m/s','Constant acceleration.', 'motion')
q('SUVAT: displacement','s=ut+½at²','{u}×{t}+0.5×{a}×{t}²',[U,AC,T],valid(lambda u,a,t:u*t+.5*a*t*t,nonnegative=('t',)),'m','Constant acceleration.','motion')
q('SUVAT: velocity squared','v²=u²+2as','{u}²+2×{a}×{s}',[U,AC,('s','Displacement','m',10)],lambda u,a,s:u*u+2*a*s,'m²/s²','A negative result means no real velocity; direction must be determined separately.')
q('SUVAT: average velocity displacement','s=(u+v)t/2','({u}+{v})×{t}/2',[U,V,T],valid(lambda u,v,t:(u+v)*t/2,nonnegative=('t',)),'m','Constant acceleration.')
q('SUVAT: displacement from final velocity','s=vt−½at²','{v}×{t}−0.5×{a}×{t}²',[V,AC,T],valid(lambda v,a,t:v*t-.5*a*t*t,nonnegative=('t',)),'m')
q('Newton second law','F=ma','{mass}×{a}',[M,AC],valid(lambda mass,a:mass*a,('mass',)),'N','Signed force along chosen axis.')
q('Weight','W=mg','{mass}×9.81',[M],valid(lambda mass:mass*G,('mass',)),'N','Earth gravity.')
q('Momentum','p=mv','{mass}×{v}',[M,V],valid(lambda mass,v:mass*v,('mass',)),'kg·m/s')
q('Impulse','J=FΔt','{f}×{t}',[FORCE,T],valid(lambda f,t:f*t,nonnegative=('t',)),'N·s','Constant force.')
q('Work','W=Fd cosθ','{f}×{d}×cos({a}°)',[FORCE,D,('a','Angle between force and motion','°',0)],valid(lambda f,d,a:f*d*cos(a),nonnegative=('f','d')),'J','Constant force.')
q('Kinetic energy','KE=½mv²','0.5×{mass}×{v}²',[M,speed],valid(lambda mass,v:.5*mass*v*v,('mass',),('v',)),'J')
q('Gravitational potential energy','ΔPE=mgh','{mass}×9.81×{h}',[M,H],valid(lambda mass,h:mass*G*h,('mass',)),'J','Relative to reference height.')
q('Power','P=W/t','{e}/{t}',[J,T],valid(lambda e,t:e/t,('t',)),'W')
def efficiency(o,i):
    pos(i); nn(o); require(o<=i,'Output must not exceed input.'); return 100*o/i
q('Efficiency','η=100 Eout/Ein','100×{o}/{i}',[('o','Useful output','J',80),('i','Input energy','J',100)],efficiency,'%')
q('Density','ρ=m/V','{mass}/{vol}',[M,('vol','Volume','m³',.01)],valid(lambda mass,vol:mass/vol,('mass','vol')),'kg/m³')
q('Pressure','p=F/A','{f}/{area}',[FORCE,('area','Area','m²',.5)],valid(lambda f,area:f/area,('area',),('f',)),'Pa')
q('Hooke law','F=−kx','−{k}×{x}',[('k','Spring constant','N/m',100),('x','Displacement','m',.1)],valid(lambda k,x:-k*x,('k',)),'N','Restoring force within elastic limit.')
q('Gravitational force','F=Gm₁m₂/r²','6.67430e−11×{m1}×{m2}/{r}²',[('m1','Mass 1','kg',5),('m2','Mass 2','kg',10),('r','Separation','m',2)],valid(lambda m1,m2,r:GRAV*m1*m2/r**2,('m1','m2','r')),'N')
q('Centripetal force','F=mv²/r','{mass}×{v}²/{r}',[M,speed,('r','Radius','m',2)],valid(lambda mass,v,r:mass*v*v/r,('mass','r'),('v',)),'N')
def projectile(v,a):
    pos(v); require(0<a<90,'Launch angle must be between 0 and 90°.')
    return {'flight time (s)':2*v*sin(a)/G,'range (m)':v*v*sin(2*a)/G,'maximum height (m)':(v*sin(a))**2/(2*G)}
q('Projectile motion','T=2v sinθ/g; R=v²sin2θ/g; H=v²sin²θ/(2g)','v={v} m/s, θ={a}°; g=9.81',[('v','Launch speed','m/s',20),('a','Launch angle','°',45)],projectile,note='No drag; equal launch and landing heights.',plot='projectile')

# Electricity, waves and optics
S='Electricity, waves and optics'
volt=('v','Voltage','V',12); current=('i','Current','A',2); res=('r','Resistance','Ω',6)
q('Ohm law: voltage','V=IR','{i}×{r}',[current,res],valid(lambda i,r:i*r,('r',)),'V',plot='ohm')
q('Ohm law: current','I=V/R','{v}/{r}',[volt,res],valid(lambda v,r:v/r,('r',)),'A',plot='ohm')
q('Ohm law: resistance','R=V/I','{v}/{i}',[volt,current],lambda v,i:div(v,i),'Ω')
q('Electrical power','P=VI','{v}×{i}',[volt,current],lambda v,i:v*i,'W','DC circuit or instantaneous power.')
q('Electrical energy','E=Pt','{p}×{t}',[('p','Power','W',60),T],valid(lambda p,t:p*t,nonnegative=('p','t')),'J')
q('Electrical charge','Q=It','{i}×{t}',[current,T],valid(lambda i,t:i*t,nonnegative=('t',)),'C')
q('Current from charge','I=Q/t','{charge}/{t}',[('charge','Charge','C',10),T],valid(lambda charge,t:charge/t,('t',)),'A')
reslist=[F('text','Resistors (comma-separated)','Ω','4, 6, 12','text')]
def resistors(text,parallel=False):
    a=series(text); pos(*a); return 1/sum(1/x for x in a) if parallel else sum(a)
add('Resistors in series','R=ΣRᵢ','R values: {text}',reslist,resistors,'Ω')
add('Resistors in parallel','1/R=Σ(1/Rᵢ)','R values: {text}',reslist,lambda text:resistors(text,True),'Ω')
freq=('f','Frequency','Hz',50); wave=('w','Wavelength','m',.5)
q('Wave speed','v=fλ','{f}×{w}',[freq,wave],valid(lambda f,w:f*w,('f','w')),'m/s')
q('Wavelength','λ=v/f','{v}/{f}',[('v','Wave speed','m/s',340),freq],valid(lambda v,f:v/f,('v','f')),'m')
q('Frequency','f=1/T','1/{t}',[('t','Period','s',.02)],valid(lambda t:1/t,('t',)),'Hz')
q('Period','T=1/f','1/{f}',[freq],valid(lambda f:1/f,('f',)),'s',plot='wave')
q('Refractive index','n=c/v','299792458/{v}',[('v','Light speed in medium','m/s',2e8)],valid(lambda v:299792458/v,('v',)))
def snell(n1,n2,a):
    pos(n1,n2); require(0<=a<90,'Choose incidence angle from 0 to below 90°.')
    x=n1*sin(a)/n2; require(x<=1+1e-12,'Total internal reflection: no refracted ray.')
    return m.degrees(m.asin(min(1,x)))
q('Snell law','θ₂=asin(n₁ sinθ₁/n₂)','asin({n1} sin({a}°)/{n2})',[('n1','Incident index','',1),('n2','Refracted index','',1.5),('a','Incidence from normal','°',45)],snell,'°')
def lens(f,u):
    pos(u); require(f!=0,'Focal length cannot be zero.'); return div(f*u,u-f)
q('Thin lens image distance','1/f=1/u+1/v; v=fu/(u−f)','{f}×{u}/({u}−{f})',[('f','Signed focal length','m',.1),('u','Real object distance','m',.3)],lens,'m','Real-is-positive convention; negative image distance indicates virtual image.')

# Thermal physics and chemistry
S='Thermal physics and chemistry'
def temperature(x,offset,scale=1):
    k=(x+offset)*scale; nn(k); return k
q('Celsius to Kelvin','K=C+273.15','{c}+273.15',[('c','Temperature','°C',25)],lambda c:temperature(c,273.15),'K')
q('Kelvin to Celsius','C=K−273.15','{k}−273.15',[('k','Temperature','K',298.15)],valid(lambda k:k-273.15,nonnegative=('k',)),'°C')
def c_to_f(c): temperature(c,273.15); return c*9/5+32
def f_to_c(f): c=(f-32)*5/9; temperature(c,273.15); return c
q('Celsius to Fahrenheit','F=9C/5+32','9×{c}/5+32',[('c','Temperature','°C',25)],c_to_f,'°F')
q('Fahrenheit to Celsius','C=5(F−32)/9','5×({f}−32)/9',[('f','Temperature','°F',77)],f_to_c,'°C')
q('Specific heat','Q=mcΔT','{mass}×{c}×{dt}',[M,('c','Specific heat','J/(kg·K)',4186),('dt','Temperature change','K',10)],valid(lambda mass,c,dt:mass*c*dt,('mass','c')),'J','No phase change.')
q('Latent heat','Q=mL','{mass}×{l}',[M,('l','Specific latent heat','J/kg',334000)],valid(lambda mass,l:mass*l,('mass','l')),'J','Magnitude during phase change.')
q('Boyle law','P₂=P₁V₁/V₂','{p}×{v1}/{v2}',[('p','Initial pressure','Pa',101325),('v1','Initial volume','m³',.02),('v2','Final volume','m³',.01)],valid(lambda p,v1,v2:p*v1/v2,('p','v1','v2')),'Pa','Constant temperature and amount.')
q('Charles law','V₂=V₁T₂/T₁','{v}×{t2}/{t1}',[('v','Initial volume','m³',.02),('t1','Initial temperature','K',300),('t2','Final temperature','K',350)],valid(lambda v,t1,t2:v*t2/t1,('v','t1','t2')),'m³','Constant pressure and amount.')
q('Ideal gas law: pressure','P=nRT/V','{n}×8.314462618×{t}/{v}',[('n','Amount','mol',1),('t','Temperature','K',300),('v','Volume','m³',.024)],valid(lambda n,t,v:n*R*t/v,('n','t','v')),'Pa','Ideal gas approximation.')
q('Moles','n=m/M','{mass}/{mm}',[('mass','Mass','g',18),('mm','Molar mass','g/mol',18)],valid(lambda mass,mm:mass/mm,('mm',),('mass',)),'mol')
q('Molar mass','M=m/n','{mass}/{n}',[('mass','Mass','g',18),('n','Amount','mol',1)],valid(lambda mass,n:mass/n,('mass','n')),'g/mol')
q('Concentration','c=n/V','{n}/{v}',[('n','Solute amount','mol',.5),('v','Solution volume','L',2)],valid(lambda n,v:n/v,('v',),('n',)),'mol/L')
def dilution(c,v1,v2):
    pos(v1,v2); nn(c); require(v2>=v1,'Final volume must be at least the initial volume for dilution.'); return c*v1/v2
q('Dilution','C₂=C₁V₁/V₂','{c}×{v1}/{v2}',[('c','Initial concentration','mol/L',1),('v1','Initial volume','L',.1),('v2','Final volume','L',.5)],dilution,'mol/L','Solute amount unchanged; final volume should be ≥ initial volume for dilution.')

# Statistics and probability
S='Statistics and probability'
from collections import Counter
data=[F('text','Data (comma-separated)','','2, 4, 4, 6, 9','text')]
def modes(a):
    counts=Counter(a); high=max(counts.values())
    return 'No repeated mode' if high==1 else [k for k,v in counts.items() if v==high]
for name,formula,fun in [('Mean','Σx/n',np.mean),('Median','Middle ordered value',np.median),('Mode','Most frequent value',modes),('Range','max−min',lambda a:max(a)-min(a)),('Population variance','Σ(x−μ)²/n',np.var),('Population standard deviation','√variance',np.std)]:
    add(name,formula,'Data: {text}',data,lambda text,f=fun:f(series(text)),plot='histogram')
def sample_sd(text):
    a=series(text); require(len(a)>1,'At least two observations required.'); return np.std(a,ddof=1)
add('Sample standard deviation','s=√(Σ(x−x̄)²/(n−1))','Data: {text}',data,sample_sd,plot='histogram')
q('Percentage','100×part/whole','100×{a}/{b}',[('a','Part','',25),('b','Whole','',80)],lambda a,b:100*div(a,b),'%')
def probability(a,b):
    a,b=integer(a),integer(b); pos(b); require(a<=b,'Favourable outcomes cannot exceed total.'); return a/b
q('Probability','P= favourable/total','{a}/{b}',[('a','Favourable outcomes','',2),('b','Equally likely outcomes','',6)],probability)
def choose(n,r,permutation=False):
    n,r=integer(n),integer(r); require(r<=n and n<=1000,'Require r≤n≤1000.'); return m.perm(n,r) if permutation else m.comb(n,r)
nr=[('n','Items','',5),('r','Selected','',2)]
q('Permutations','n!/(n−r)!','P({n},{r})',nr,lambda n,r:choose(n,r,True))
q('Combinations','n!/(r!(n−r)!)','C({n},{r})',nr,choose)
def regression(x,y):
    a,b=series(x),series(y); require(len(a)==len(b) and len(a)>=2 and len(set(a))>1,'Equal lengths, at least two distinct x values required.')
    slope,intercept=np.polyfit(a,b,1)
    return {'slope':slope,'intercept':intercept}
add('Linear regression','ŷ=mx+b (least squares)','x=[{x}]; y=[{y}]',[F('x','x values','','1,2,3,4','text'),F('y','y values','','2,4,5,8','text')],regression,plot='regression')

# Calculus extension
S='Calculus (extension)'
x=sp.Symbol('x')
def polynomial(a,b,c): return a*x**2+b*x+c
def derivative(a,b,c): return sp.diff(polynomial(a,b,c),x)
add('Differentiate quadratic','d(ax²+bx+c)/dx=2ax+b','d(({a})x²+({b})x+({c}))/dx',abc,derivative,plot='quadratic')
add('Indefinite integral','∫(ax²+bx+c)dx=ax³/3+bx²/2+cx+C','∫(({a})x²+({b})x+({c}))dx',abc,lambda a,b,c:str(sp.integrate(polynomial(a,b,c),x))+' + C')
def definite(a,b,c,l,h): return sp.integrate(polynomial(a,b,c),(x,l,h))
add('Definite integral (signed area)','∫ₗʰ f(x)dx','∫ from {l} to {h} of ({a})x²+({b})x+({c})',abc+[F('l','Lower bound','',0),F('h','Upper bound','',3)],definite,note='Signed area, not total geometric area.',plot='integral')
def tangent(a,b,c,p):
    y=a*p*p+b*p+c; slope=2*a*p+b
    return {'gradient':slope,'tangent equation':str(slope*(x-p)+y)}
add('Tangent line','y=f(p)+f′(p)(x−p)','f(x)=({a})x²+({b})x+({c}); p={p}',abc+[F('p','x coordinate','',2)],tangent,plot='tangent')
