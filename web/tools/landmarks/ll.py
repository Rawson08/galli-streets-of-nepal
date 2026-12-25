# game x,z <-> lat,lon through UTM 44N, origin = Traffic Chowk; game x=e+232, z=-n-22
import math
def utm(lat,lon):
    a=6378137;f=1/298.257223563;e2=f*(2-f);k0=.9996;p=math.radians(lat);l=math.radians(lon-81);N=a/math.sqrt(1-e2*math.sin(p)**2);T=math.tan(p)**2;ep=e2/(1-e2);C=ep*math.cos(p)**2;A=math.cos(p)*l
    M=a*((1-e2/4-3*e2**2/64-5*e2**3/256)*p-(3*e2/8+3*e2**2/32+45*e2**3/1024)*math.sin(2*p)+(15*e2**2/256+45*e2**3/1024)*math.sin(4*p)-(35*e2**3/3072)*math.sin(6*p))
    return 500000+k0*N*(A+(1-T+C)*A**3/6+(5-18*T+T*T+72*C-58*ep)*A**5/120),k0*(M+N*math.tan(p)*(A*A/2+(5-T+9*C+4*C*C)*A**4/24+(61-58*T+T*T+600*C-330*ep)*A**6/720))
E0,N0=utm(27.7019,83.4662)
def toxz(lat,lon):e,n=utm(lat,lon);return e-E0+232.25,-(n-N0)-21.89
def toll(x,z):
    la,lo=27.7019,83.4662
    for _ in range(6):
        X,Z=toxz(la,lo);la-=(z-Z)/110800;lo+=(x-X)/98600
    return round(la,6),round(lo,6)
if __name__=='__main__':
    import sys
    for a in sys.argv[1:]:
        x,z=map(float,a.split(','));print(a,'%f,%f'%toll(x,z))
