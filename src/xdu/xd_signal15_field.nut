// Continue while players are pouring. Leave the late Tank and evacuation
// finale to the stock Director after EndCustomScriptedStage.
DirectorOptions <- {
    CommonLimit = 26
    MaxSpecials = 3
    SpecialRespawnInterval = 23
    MobMinSize = 10
    MobMaxSize = 16
    MobSpawnMinTime = 24
    MobSpawnMaxTime = 39
    RelaxMinInterval = 10
    RelaxMaxInterval = 20
}
Director.ResetMobTimer()
printl("[XD] open collection stage")

