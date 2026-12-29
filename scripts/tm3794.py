import math,numpy as np
def tm(la,lo):      # Slovenia 1996 / TM (EPSG:3794)
    a=6378137.;f=1/298.257222101;k0=.9999;e2=f*(2-f);ep=e2/(1-e2);p=np.radians(la);l=np.radians(np.asarray(lo)-15.);N=a/np.sqrt(1-e2*np.sin(p)**2);T=np.tan(p)**2;C=ep*np.cos(p)**2;A=l*np.cos(p)
    M=a*((1-e2/4-3*e2**2/64-5*e2**3/256)*p-(3*e2/8+3*e2**2/32+45*e2**3/1024)*np.sin(2*p)+(15*e2**2/256+45*e2**3/1024)*np.sin(4*p)-35*e2**3/3072*np.sin(6*p))
    return 500000+k0*N*(A+(1-T+C)*A**3/6),-5000000+k0*(M+N*np.tan(p)*(A**2/2+(5-T+9*C+4*C*C)*A**4/24))
