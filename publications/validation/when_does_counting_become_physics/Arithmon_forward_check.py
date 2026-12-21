"""Standalone electroweak calculations for Appendices B.0 and B.3 of the essay
"Arithmon: When Does Counting Become Physics?" (B. de La Fourniere, December 2026).
The low-Z runs extrapolate the mass fit. Angle transport is approximate.
Only the fixed-Z controls evaluate the published fits near their calibration points.
Python 3, standard library. Outputs use GeV unless indicated.
"""
from math import sqrt, log, pi

V_F = 246.220                      # GeV, as in the essay
A_MEAS = 137.035999177             # alpha^-1(0), CODATA 2022
A_DICT = 137 + 65/1952             # dictionary value of alpha^-1(0)

# --- Awramik et al. fit (two published versions) -------------------------------------------
AW = {
 "eq8 (10 GeV-1 TeV)":  dict(m0=80.3779, c=[0.05427, 0.008931, 0.0000882, 0.000161, 1.070, 0.5237, 0.0679, 0.00179, 0.0000664, 0.0795, 114.9]),
 "eq9 (100 GeV-1 TeV)": dict(m0=80.3779, c=[0.05263, 0.010239, 0.000954, -0.000054, 1.077, 0.5252, 0.0700, 0.004102, 0.000111, 0.0774, 115.0]),
}
def mw_fit(MH, mt, MZ, dal=0.05926, als=0.1187, version="eq9 (100 GeV-1 TeV)"):
    p = AW[version]; c = p["c"]
    dH = log(MH/100); dh = (MH/100)**2; dt = (mt/174.3)**2 - 1
    dZ = MZ/91.1875 - 1; da = dal/0.05907 - 1; das = als/0.119 - 1
    return (p["m0"] - c[0]*dH - c[1]*dH**2 + c[2]*dH**4 + c[3]*(dh-1) - c[4]*da
            + c[5]*dt - c[6]*dt**2 - c[7]*dH*dt + c[8]*dh*dt - c[9]*das + c[10]*dZ)

def mw_shift_alpha(MW, MZ, ainv):
    """First-order change of M_W when alpha(0) differs from the measured value (fit assumes the latter)."""
    c2 = MW*MW/(MZ*MZ); s2 = 1 - c2
    return MW*(1 + 0.5*s2/(s2-c2)*log(A_MEAS/ainv))

# --- PDG 2024 MS-bar benchmarks and their leading m_t transport -----------------------------
RHO0, DRW0, C0, MT0 = 1.01016, 0.06937, 1.0349, 172.61
def rho_t(mt): return 0.00934*(mt/MT0)**2
def rho_hat(mt): return RHO0 + rho_t(mt) - rho_t(MT0)

def msbar_forward(MZ, mt, ainv, rho=None, drw=DRW0):
    """Inputs G_F, alpha, M_Z -> (s_hat^2, M_W) from M_W = A0/(s(1-drW)^.5), M_Z = M_W/(rho^.5 c)."""
    rho = rho_hat(mt) if rho is None else rho
    x = pi*V_F**2/ainv/(MZ*MZ*rho*(1-drw))
    s2 = (1 - sqrt(1-4*x))/2
    return s2, MZ*sqrt(rho*(1-s2))

def onshell_to_msbar(MW, MZ, mt, c_ref=C0, sw2_ref=0.2234):
    sw2 = 1 - MW*MW/(MZ*MZ)
    c = c_ref + rho_t(mt)*(1-sw2)/sw2 - rho_t(MT0)*(1-sw2_ref)/sw2_ref   # c ~ 1 + rho_t/tan^2
    return c*sw2, c

def point(L, u, h, r):
    MH = V_F*sqrt(2*L); return dict(MH=MH, mt=MH/u, MW=MH/h, MZ=MH/h/r, r=r, h=h, L=L)

MODEL = point(sqrt(17)/32, 8/11, 81/52, 37/42)
REF = point(0.12913601991555962, 0.7249710312862109, 1.557069528698087, 0.8812846879904022)

def run(name, P, ainv, s_target, quiet=False):
    mw_a = mw_shift_alpha(mw_fit(P["MH"], P["mt"], P["MZ"]), P["MZ"], ainv)
    s_os, c = onshell_to_msbar(mw_a, P["MZ"], P["mt"])
    s_ms, mw_ms = msbar_forward(P["MZ"], P["mt"], ainv)
    if not quiet:
        print(f"\n== {name} ==")
        print(f"inputs  M_H={P['MH']:.3f}  m_t={P['mt']:.3f}  M_Z={P['MZ']:.4f}  alpha^-1={ainv:.6f}")
        print(f"M_W forward: two-loop fit {mw_a:.4f} | MS-bar benchmarks {mw_ms:.4f} | entry/reference {P['MW']:.4f}"
              f"  -> entry minus forward: {1e3*(P['MW']-mw_a):+.1f} / {1e3*(P['MW']-mw_ms):+.1f} MeV")
        print(f"s^2 forward: via fit + c={c:.5f}: {s_os:.6f} | MS-bar benchmarks {s_ms:.6f} | target {s_target:.6f}"
              f"  -> forward minus target: {s_os-s_target:+.6f} / {s_ms-s_target:+.6f}")
    return mw_a, mw_ms, s_os, s_ms


# Check the coefficient maps against the normalization point.
for fit in AW:
    assert abs(mw_fit(100,174.3,91.1875,.05907,.119,fit)-80.3779)<1e-10
ref = run("November reference control",REF,A_MEAS,.23122)
trial = run("Extrapolation, measured charge",MODEL,A_MEAS,3/13)
mod = run("Extrapolation, first-order shift to the dictionary charge",MODEL,A_DICT,3/13)
print("dictionary charge minus reference, MeV and squared sines",
      [(x-y)*(1000 if j<2 else 1) for j,(x,y) in enumerate(zip(mod,ref))])
P=MODEL
H,t,z=P["MH"],P["mt"],P["MZ"]
sdrop=1-P["r"]**2/rho_hat(t)
scharge=pi*P["h"]**2/(2*A_DICT*P["L"]*(1-DRW0))
print("keep W, inferred Z and s",P["MW"]/sqrt(rho_hat(t)*(1-scharge)),scharge)
print("keep ratio alone, s",sdrop)
print("Z offset in units of 2.1 MeV",(z-91.1875)/.0021)
for zz in [91.1875,z]:
    for fit in AW:
        w=mw_fit(H,t,zz,version=fit)
        print("Z, fit, W, W minus dictionary W, W minus ratio target",zz,fit,w,w-P["MW"],w-zz*P["r"])
w0=mw_fit(H,t,91.1875,.05907,.119)
print("ACFW central nuisance control",w0)
assert abs(w0-80.350996)<1e-6
for dal,al in [(.05916,.1187),(.05936,.1187),(.05926,.1180)]:
    print("fit shift MeV",dal,al,1000*(mw_fit(H,t,z,dal,al)-trial[0]))
# DGG eq. (44), Table 2, at their own Z, alpha_s and hadronic inputs.
def dgg(H,t):
    d=log(H/125.15)
    q=(t/173.34)**2-1
    return .2314483+.0005001*d-.0026004*q+.0000279*d*q
assert dgg(125.15,173.34)==.2314483
print("DGG native definition",dgg(H,t))
assert abs(dgg(H,t)-.231491836)<1e-9
# Withhold the proposed angle and vary the comparison target. The outputs must not change.
assert mod==run("masked",P,A_DICT,float("nan"),quiet=True)
assert abs(mod[0]-80.2167)<.0001 and abs(mod[3]-.232081)<1e-6

# Appendix B.0. Frozen conventions, Supplement S3 line 41 and its data file.
from math import isclose
MW26,MZ26 = 80.3625,91.1879
eW,eZ = .0077,.0020
entries = {
    'L': (P['L'],.12913601991555962,.00022704327005053238),
    'h': (P['h'],1.557069528698087,.0013769042070577312),
    'r': (P['r'],.8812846879904022,.00008662503543853557)}
pulls=[(x-c)/e for x,c,e in entries.values()]
print('individual offsets for L, h, r',pulls)
assert abs(pulls[0])<2 and abs(pulls[1])<2 and abs(pulls[2])>3
assert isclose(MW26/MZ26,entries['r'][1],rel_tol=1e-14)
# Rebuild from primitive masses to check cancellation for arbitrary Higgs mass.
for mh in [100.,125.13,160.]:
    L_=mh**2/(2*V_F**2)
    h_=mh/MW26
    r_=MW26/MZ26
    assert isclose(sqrt(2*L_)/h_,MW26/V_F,rel_tol=1e-14)
    assert isclose(sqrt(2*L_)/h_/r_,MZ26/V_F,rel_tol=1e-14)
for name,q,mass,err in [('W',sqrt(2*P['L'])/P['h'],MW26,eW),
                         ('Z',sqrt(2*P['L'])/P['h']/P['r'],MZ26,eZ)]:
    shift=q*V_F-mass
    print(name,'ratio, reference ratio, mass, MeV difference, in mass error units',
          q,mass/V_F,q*V_F,1000*shift,shift/err)
    assert isclose(q*V_F,P['M'+name],rel_tol=1e-14)
    assert round(shift/err,1)=={'W':-15.8,'Z':-52.0}[name]
# Same MS-bar approximations, change only Z. No numerical estimate of omitted loops.
s_external=msbar_forward(MZ26,t,A_DICT)[0]
print('fixed correction Z control',s_external,mod[3]-s_external)
assert abs(mod[3]-s_external-.0007574033)<1e-9
base=dgg(125.15,173.34)
print('DGG baseline, trial, difference',base,dgg(H,t),dgg(H,t)-base)
assert abs(dgg(H,t)-base-.000043536)<1e-9
print('ACFW at nominal Z: fit - reference; reference - dictionary; sum (MeV)',
      1000*(w0-MW26),1000*(MW26-P['MW']),1000*(w0-P['MW']))
