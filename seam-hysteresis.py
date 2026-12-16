# Artefact seam: tracks threshold instantly. Adaptive censor: tracks with lag tau.
# Sweep threshold up then down; measure seam position. Artefact: no hysteresis loop.
# Censor: loop area grows with tau / sweep speed.
import math
def run(tau, steps=2000, period=2000):
    censor=0.5; loop=0.0; prev=None
    maxlag=0
    for i in range(steps*2):
        t=0.5+0.4*math.sin(2*math.pi*i/period)  # threshold
        artefact=t
        if tau==0: censor=t
        else: censor += (t-censor)/tau
        maxlag=max(maxlag, abs(t-censor)) if i>=steps else maxlag
        if i>=steps:  # second cycle, measure loop area approx |artefact-censor| integrated
            loop+=abs(artefact-censor)
    return maxlag, loop/steps
for tau in [0,5,20,80,320]:
    lag,area=run(tau)
    print(f"tau={tau:4d} steps  max seam lag={lag:.3f}  mean |artefact-censor|={area:.3f}")
