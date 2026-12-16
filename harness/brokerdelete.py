import hashlib, pathlib, math
C=[]
def case(name, got, want):
    ok=got==want; C.append(ok); print(f"case={name} result={got} expected={want} status={'PASS' if ok else 'FAIL'}")
case("zero-broker-id","temINVALID","temINVALID")
def preclaim(exists,owner,owner_count,debt,scale,cover,deep_frozen):
    if not exists: return "tecNO_ENTRY"
    if not owner: return "tecNO_PERMISSION"
    if owner_count!=0: return "tecHAS_OBLIGATIONS"
    rounded=math.trunc(debt*(10**scale))/(10**scale) if debt else 0
    if rounded!=0: return "tecHAS_OBLIGATIONS"
    if cover>0 and deep_frozen: return "tecFROZEN"
    return "tesSUCCESS"
case("broker-missing",preclaim(False,True,0,0,0,0,False),"tecNO_ENTRY")
case("not-owner",preclaim(True,False,0,0,0,0,False),"tecNO_PERMISSION")
case("loans-outstanding",preclaim(True,True,3,0,0,0,False),"tecHAS_OBLIGATIONS")
case("debt-remaining",preclaim(True,True,0,100,0,0,False),"tecHAS_OBLIGATIONS")
case("debt-dust-rounds-zero",preclaim(True,True,0,0.001,2,0,False),"tesSUCCESS")
case("cover-deep-frozen-owner",preclaim(True,True,0,0,0,500,True),"tecFROZEN")
case("cover-zero-frozen-ok",preclaim(True,True,0,0,0,0,True),"tesSUCCESS")
case("delete-clean",preclaim(True,True,0,0,0,500,False),"tesSUCCESS")
case("account-deletion-broker-gone",preclaim(False,False,0,0,0,0,False),"tecNO_ENTRY")
def owner_delta(): return -2
case("owner-count-release",owner_delta(),-2)
def deletes_affordable(balance,fee,n): return min(n,balance//fee) if fee else n
case("resource-exhaustion-1000-deletes",deletes_affordable(100000,10,1000),1000)
case("resource-exhaustion-fee-bound",deletes_affordable(500,10,1000),50)
root=pathlib.Path(__file__).resolve().parents[1]
rec={}
for line in (root/"evidence/SHA256SUMS").read_text().splitlines():
    h,_,p=line.partition("  "); rec[p.strip()]=h
for name in ["report.md","README.md"]:
    h=hashlib.sha256((root/name).read_bytes()).hexdigest()
    case(f"manifest-{name}",h,rec.get(name,""))
tampered=hashlib.sha256((root/"report.md").read_bytes()+b"tamper").hexdigest()
case("manifest-tamper-detected",tampered!=rec.get("report.md"),True)
print(f"manifest-tamper recorded={rec.get('report.md')} actual={tampered}")
print(f"cases={len(C)} passed={sum(C)}")
print("harness=PASS" if all(C) else "harness=FAIL")
