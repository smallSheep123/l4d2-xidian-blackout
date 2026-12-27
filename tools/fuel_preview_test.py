"""Offline browser check. Run python tools/fuel_preview_test.py dist/preview.html."""
import argparse
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


QA = r"""
const requireFuel=(ok,msg)=>{ if(!ok)throw Error("fuel QA "+msg); };
requireFuel(fuel && fuel.phase===0 && fuel.point>=0 && fuel.exit>=0,"config");
const gotoFuel=()=>{$("objective").click();usableDevice();};
const trigger=()=>{
  for(const type of ["keydown","keyup"])
    window.dispatchEvent(new KeyboardEvent(type,{code:"KeyE",key:"e",bubbles:true}));
  usableDevice();
};
const originalStep=step;
teleport(fuel.point);usableDevice();
requireFuel(selected?.type==="call","radio 1");
trigger();requireFuel(fuel.phase===1 && selected?.type==="call","radio 2");
trigger();requireFuel(fuel.phase===2 && !fuel.carrying,"start");
for(let i=0;i<fuel.need;i++){
  showFuelMeshes();
  const visible=k=>garden.groups.get(k+".0").rows.filter(row=>row[3]>0).length;
  requireFuel(visible("fuelCan")===fuel.need-i && visible("fuelTick")===i,"instances "+i);
  gotoFuel();requireFuel(selected?.type==="can","pickup "+i);
  trigger();requireFuel(fuel.carrying,"carry "+i);
  gotoFuel();requireFuel(selected?.type==="pour","port "+i);
  const press=()=>startPour({button:0,preventDefault(){},currentTarget:{setPointerCapture(){}}});
  const simulate=duration=>{while(duration>0){const d=Math.min(duration,.25);fuelTick(fuel.last+1000*d);duration-=d;}};
  requireFuel(press(),"begin");
  simulate(fuel.pour*.5);window.dispatchEvent(new PointerEvent("pointerup"));
  requireFuel(fuel.poured===0 && fuel.delivered===i,"cancel");
  const facing=yaw;yaw+=Math.PI;
  requireFuel(!press(),"look away");yaw=facing;
  requireFuel(press(),"restart");
  simulate(fuel.pour+.05);usableDevice();
  requireFuel(fuel.delivered===i+1 && !fuel.carrying,"filled "+i);
}
requireFuel(fuel.phase===2,"timer required");
teleport(fuel.exit);
const saved=fuel.elapsed;
fuelTick(fuel.last+500);
requireFuel(saved===fuel.elapsed,"pause outside the radius");
teleport(fuel.point);
for(let i=0;i<fuel.hold+2;i++)fuelTick(fuel.last+1000);
usableDevice();requireFuel(fuel.phase===3,"departure");
gotoFuel();requireFuel(fuel.phase===4 && !powered && step===originalStep,"finish");
render();requireFuel(gl.getError()===gl.NO_ERROR,"GL");
console.log("verified fuel",fuel.delivered,fuel.elapsed,"seconds");
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("page", type=Path, nargs="?", default=Path("dist/preview.html"))
    parser.add_argument("--browser", type=Path)
    args = parser.parse_args()
    browser = args.browser
    if not browser:
        cache = Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright"
        browser = next(cache.glob("chromium_headless_shell-*/chrome-headless-shell-win64/chrome-headless-shell.exe"), None)
    if not browser:
        parser.error("Provide a local Chromium headless shell via --browser")
    html = args.page.read_text(encoding="utf8")
    marker = '  render();\n  $("load").hidden=true;'
    assert html.count(marker) == 1, "preview startup not found"
    with TemporaryDirectory(prefix="xdu-fuel-") as folder:
        test = Path(folder) / "check.html"
        test.write_text(html.replace(marker, QA + marker), encoding="utf8")
        result = subprocess.run([
            browser, "--headless", "--enable-unsafe-swiftshader", "--use-angle=swiftshader",
            "--autoplay-policy=no-user-gesture-required", "--window-size=900,600",
            "--virtual-time-budget=30000", "--screenshot=" + str(test.with_suffix(".png")),
            test.as_uri()], capture_output=True, check=True, timeout=180,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    log = result.stderr.decode("utf8", "replace")
    assert "verified fuel" in log and "Error:" not in log, log
    print(next(line for line in log.splitlines() if "verified fuel" in line))


if __name__ == "__main__":
    main()
