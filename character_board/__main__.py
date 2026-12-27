import argparse,json,sys
from pathlib import Path
from .contract import validate

def main():
    p=argparse.ArgumentParser(description="Offline character board metadata preflight")
    p.add_argument("contract",type=Path)
    args=p.parse_args()
    try:
        data=json.loads(args.contract.read_text(encoding="utf-8"))
        result=validate(data)
    except (OSError,UnicodeError,ValueError) as e:
        result={"status":"BLOCKED","errors":["invalid input JSON"],"visual_verified":False}
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0 if result["status"]=="PREFLIGHT_READY" else 1
if __name__=="__main__":sys.exit(main())
