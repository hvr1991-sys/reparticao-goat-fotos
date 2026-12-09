import json,sys
C=json.load(open('corte.json'))
def ed(t):
    for c in C:
        a,b=c['orig']
        if t<=b+1e-6:
            return round(c['ed'][0]+max(0,t-a),2)
    return round(C[-1]['ed'][1],2)
if __name__=='__main__':
    W=json.load(open(sys.argv[1]))
    print(' '.join(f"{x['w']}@{ed(x['start'])}" for x in W))
    print('CUTS(ed):',[c['ed'][0] for c in C[1:]])
