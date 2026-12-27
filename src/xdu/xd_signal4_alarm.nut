// Residential street, scoped to the siren. The moving fight should be
// gentler than the chapter 9 escape, especially with three bots on Easy.
local diff = "normal"
try { diff = Convars.GetStr("z_difficulty").tolower() } catch(e) {}
local easy = diff == "easy"
local hard = diff == "hard" || diff == "impossible"
DirectorOptions <- {
    ProhibitBosses = true
    MobSpawnMinTime = easy ? 8 : (hard ? 3 : 4)
    MobSpawnMaxTime = easy ? 12 : (hard ? 5 : 6)
    MobMinSize = easy ? 6 : (hard ? 16 : 14)
    MobMaxSize = easy ? 10 : (hard ? 21 : 19)
    MobMaxPending = easy ? 11 : (hard ? 23 : 21)
    CommonLimit = easy ? 20 : (hard ? 33 : 30)
    SustainPeakMinTime = easy ? 3 : 5
    SustainPeakMaxTime = easy ? 5 : 8
    RelaxMinInterval = easy ? 9 : (hard ? 4 : 6)
    RelaxMaxInterval = easy ? 13 : (hard ? 7 : 10)
    IntensityRelaxThreshold = easy ? 0.76 : (hard ? 0.93 : 0.86)
}
Director.ResetMobTimer()
printl("[XD] street pursuit live " + diff)
