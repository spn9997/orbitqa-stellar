#!/usr/bin/env python3
"""OrbitQA CLI - testnet only demo. Ephemeral keys are generated in-memory and never saved."""
import argparse, base64, json, sys, time, urllib.request
from pathlib import Path
from stellar_sdk import Asset, Keypair, Network, Server, TransactionBuilder, HashMemo
from .core import report_hash, canonical_report, verdict
HORIZON="https://horizon-testnet.stellar.org"
def friendbot(pub):
    for attempt in range(4):
        try:
            req=urllib.request.Request(f"https://friendbot.stellar.org/?addr={pub}",headers={"User-Agent":"OrbitQA/1.0"})
            with urllib.request.urlopen(req,timeout=30) as r:
                return r.status
        except Exception:
            if attempt==3: raise
            time.sleep(3*(attempt+1))
def demo(report_path):
    data=Path(report_path).read_bytes(); report=json.loads(data)
    # Hash canonical form so re-serialising the same report verifies identically
    h=report_hash(canonical_report(report))
    client, tester = Keypair.random(), Keypair.random()
    print("Funding ephemeral TESTNET accounts via Friendbot (keys never saved)...")
    friendbot(client.public_key); friendbot(tester.public_key)
    server=Server(HORIZON); acct=server.load_account(client.public_key)
    tx=(TransactionBuilder(acct,Network.TESTNET_NETWORK_PASSPHRASE,base_fee=100)
        .append_payment_op(tester.public_key,Asset.native(),"1")
        .add_memo(HashMemo(h)).set_timeout(60).build())
    tx.sign(client); resp=server.submit_transaction(tx)
    out={"network":"stellar-testnet","client":client.public_key,"tester":tester.public_key,
         "amount_xlm":"1","verdict":verdict(report),"report_sha256":h.hex(),
         "tx_hash":resp["hash"],"explorer":f"https://stellar.expert/explorer/testnet/tx/{resp['hash']}"}
    print(json.dumps(out,indent=2)); return out
def verify(tx_hash, report_path):
    report=json.loads(Path(report_path).read_bytes()); h=report_hash(canonical_report(report)).hex()
    with urllib.request.urlopen(f"{HORIZON}/transactions/{tx_hash}",timeout=30) as r:
        tx=json.load(r)
    memo_hex=base64.b64decode(tx.get("memo","")).hex() if tx.get("memo_type")=="hash" else None
    ok = memo_hex==h and tx.get("successful") is True
    print(json.dumps({"tx_hash":tx_hash,"memo_type":tx.get("memo_type"),"onchain_memo_hex":memo_hex,
                      "report_sha256":h,"successful":tx.get("successful"),"MATCH":ok},indent=2))
    return 0 if ok else 1
def main():
    p=argparse.ArgumentParser(prog="orbitqa"); s=p.add_subparsers(dest="cmd",required=True)
    d=s.add_parser("demo"); d.add_argument("--report",default="examples/test-report.json")
    v=s.add_parser("verify"); v.add_argument("--tx",required=True); v.add_argument("--report",default="examples/test-report.json")
    a=p.parse_args()
    if a.cmd=="demo": demo(a.report)
    else: sys.exit(verify(a.tx,a.report))
if __name__=="__main__": main()
