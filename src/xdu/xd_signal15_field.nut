// The relay dispatches individual attackers. Do not replenish kills or
// run a second, timer-driven mob on top of its two finite groups.
DirectorOptions <- {
    ProhibitBosses = true
    TankLimit = 1
    MaxSpecials = 0
    CommonLimit = 16
    WanderingZombieDensityModifier = 0.0
    MobSpawnSize = 0
    MobMinSize = 0
    MobMaxSize = 0
    MobMaxPending = 0
    MegaMobSize = 0
    BileMobSize = 0
    MobSpawnMinTime = 3600
    MobSpawnMaxTime = 3600
}
Director.ResetMobTimer()
printl("[XD] bounded collection stage")

