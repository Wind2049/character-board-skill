import argparse,json,sys
from pathlib import Path
from .contract import validate

class DuplicateKeyError(ValueError):
    """An ambiguous JSON contract must not reach metadata validation."""


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateKeyError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def main():
    p=argparse.ArgumentParser(description="Offline character board metadata preflight")
    p.add_argument("contract",type=Path)
    args=p.parse_args()
    try:
        data=json.loads(args.contract.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        result=validate(data)
    except DuplicateKeyError as e:
        result={"status":"BLOCKED","errors":[str(e)],"visual_verified":False}
    except (OSError,UnicodeError,ValueError) as e:
        result={"status":"BLOCKED","errors":["invalid input JSON"],"visual_verified":False}
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0 if result["status"]=="PREFLIGHT_READY" else 1
if __name__=="__main__":sys.exit(main())
