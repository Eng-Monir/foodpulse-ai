"""Compare both classifiers on exactly the same synthetic evaluation set."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from baseline_v2 import MODEL as old
from ml_sentiment import MODEL as new,TEST,REGRESSION
def result(model):
    n=sum(model.predict(t)==l for t,l in TEST)
    return {"correct":n,"total":len(TEST),"accuracy":round(n/len(TEST),4),
            "regressions":[{"text":t,"expected":l,"predicted":model.predict(t)} for t,l in REGRESSION]}
if __name__=="__main__":
    print(json.dumps({"data":"synthetic","v2":result(old),"v3":result(new)},ensure_ascii=False,indent=2))
