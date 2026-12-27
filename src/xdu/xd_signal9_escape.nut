// The D terrace / E passage / F west wing run is a non-finale onslaught.
// Scope belongs to info_director. Never change server cvars, stock NAV,
// survivor damage, special classes, or scripted finale state.
local diff = "normal"
try { diff = Convars.GetStr("z_difficulty").tolower() } catch(e) {}
local easy = diff == "easy"
local veteran = diff == "hard" || diff == "impossible"
DirectorOptions <- {
    ProhibitBosses = true
    MobSpawnMinTime = easy ? 5 : 2
    MobSpawnMaxTime = easy ? 8 : 4
    MobMinSize = easy ? 10 : (veteran ? 20 : 18)
    MobMaxSize = easy ? 15 : (veteran ? 26 : 24)
    MobMaxPending = easy ? 16 : (veteran ? 29 : 26)
    CommonLimit = easy ? 24 : (veteran ? 39 : 36)
    SustainPeakMinTime = easy ? 4 : 8
    SustainPeakMaxTime = easy ? 7 : 12
    RelaxMinInterval = easy ? 7 : (veteran ? 3 : 4)
    RelaxMaxInterval = easy ? 10 : (veteran ? 6 : 7)
    IntensityRelaxThreshold = easy ? 0.78 : (veteran ? 0.97 : 0.9)
}
// The return leg crosses earlier NAV flow. This is only a preference.
// The script near the team can use the actual direction of the next leg.
try { DirectorOptions.PreferredMobDirection <- SPAWN_IN_FRONT_OF_SURVIVORS } catch(e) {}
Director.ResetMobTimer()
printl("[XD] D/E/F run live " + diff)
