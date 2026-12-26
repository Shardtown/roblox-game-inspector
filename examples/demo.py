"""Generate a fictional audit in a temporary directory, never in the current game."""
from pathlib import Path
import tempfile
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"plugins/roblox-inspector/scripts"))
import inspector as i

root=Path(tempfile.mkdtemp(prefix="roblox-inspector-demo-"))
i.init(root,"Fictional block-building game","demo-r1","deep")
i.add(root,"tutorial","P0","Synthetic small-screen error","DummySpeech:100","Dialog fits","Synthetic clamp error","Fixture only","simulation","fictional fixture",approval="Example only")
i.check(root,"T1","testing","not-run",True,"Fresh profile on real phone")
i.check(root,"T2","data","not-run",True,"Isolated save retry")
i.checkpoint(root,"Run synthetic mobile case","Fictional data, not a real Roblox review.")
i.report(root)
print(root)
